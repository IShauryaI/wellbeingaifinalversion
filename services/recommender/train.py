"""Train the recommender on patient reviews and measure it on reviews it has never seen.

    python train.py path/to/train.jsonl path/to/test.jsonl

The data is the UCI Drug Review dataset (Drugs.com). Each review has a medicine, a
condition, a rating from 1 to 10 and the patient's own words.
"""

import argparse
import html
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier

from app.text import clean, hide_medicines

MODEL = Path(__file__).resolve().parent / "model"
CONDITIONS = 60
WORDS = 40_000
MIN_REVIEWS = 30
# Medicines with a high risk of addiction are never suggested.
CONTROLLED = re.compile(
    r"codone|codeine|morph|fentanyl|tramadol|tapentadol|methadone|buprenorphine|suboxone|percocet|vicodin|norco|"
    r"oxycontin|opana|dilaudid|nucynta|ultram|subutex|zubsolv|lam\b|zepam|xanax|ativan|valium|klonopin|restoril|"
    r"amphetamine|adderall|vyvanse|ritalin|concerta|methylphenidate|focalin|daytrana|strattera|phentermine|adipex|"
    r"zolpidem|ambien|lunesta|eszopiclone|zaleplon|sonata|butalbital|fioricet|carisoprodol|soma\b|belviq|qsymia|"
    r"phendimetrazine|diethylpropion|benzphetamine|dexmethylphenidate|lisdex|armodafinil|modafinil|provigil|nuvigil|testosterone|xyrem|oxybate|suvorexant|belsomra|dronabinol|marinol|"
    r"pregabalin|lyrica|lacosamide|vimpat|evekeo|desoxyn|zenzedi|mydayis|contrave|meperidine|demerol|duragesic|dexedrine|bunavail|tenuate|levorphanol|pentazocine|barbital|meprobamate",
    re.I,
)
# Many medicines for these need close control by a doctor, so none are listed.
DOCTOR_ONLY = {"ADHD", "Back Pain", "Narcolepsy", "Opiate Dependence", "Opiate Withdrawal", "Pain", "Weight Loss"}
SPELLING = {
    "Obsessive Compulsive Disorde": "Obsessive Compulsive Disorder",
    "Generalized Anxiety Disorde": "Generalized Anxiety Disorder",
    "Overactive Bladde": "Overactive Bladder",
    "ibromyalgia": "Fibromyalgia",
    "Bipolar Disorde": "Bipolar Disorder",
    "Major Depressive Disorde": "Major Depressive Disorder",
    "Panic Disorde": "Panic Disorder",
}
SAME = {
    "Major Depressive Disorder": "Depression",
    "Anxiety and Stress": "Anxiety",
    "Generalized Anxiety Disorder": "Anxiety",
    "Chronic Pain": "Pain",
    "Obesity": "Weight Loss",
    "Migraine Prevention": "Migraine",
}


def load(paths: list) -> pd.DataFrame:
    data = pd.concat([pd.read_json(path, lines=True) for path in paths], ignore_index=True)
    known = data.condition.notna() & ~data.condition.astype(str).str.contains("span>|Not Listed", regex=True)
    data = data[known].copy()
    data["condition"] = data.condition.replace(SPELLING).replace(SAME)
    data["text"] = data.review.map(clean)
    # The same review often appears under a brand name and a generic name.
    data["copy"] = data.duplicated("text")
    top = data.loc[~data["copy"], "condition"].value_counts().index[:CONDITIONS]
    return data[data.condition.isin(top)]


def medicine_words(data: pd.DataFrame) -> set:
    everyday = set("iron calcium vitamin water sodium plus extra strength cream patch relief sleep night daytime allergy cold sinus pain women daily birth control".split())
    words = {word for name in data.drugName.str.lower().unique() for word in re.split(r"[^a-z]+", name) if len(word) > 4}
    return words - everyday


def rank_medicines(data: pd.DataFrame) -> dict:
    """Best rated medicines for each condition. Few reviews pull a rating toward the average."""
    reviews = data.drop_duplicates(["text", "drugName"])
    table = {}
    for condition, group in reviews.groupby("condition"):
        if condition in DOCTOR_ONLY:
            table[condition] = []
            continue
        average = group.rating.mean()
        medicines = group.groupby("drugName").rating.agg(["count", "mean", lambda r: (r >= 7).mean()])
        medicines.columns = ["reviews", "rating", "satisfied"]
        medicines = medicines[(medicines.reviews >= MIN_REVIEWS) & ~medicines.index.str.contains(CONTROLLED)]
        medicines["score"] = (medicines.rating * medicines.reviews + average * 50) / (medicines.reviews + 50)
        table[condition] = [
            {"name": html.unescape(name), "reviews": int(row.reviews), "average_rating": round(row.rating, 1), "satisfied_percent": round(row.satisfied * 100)}
            for name, row in medicines.sort_values("score", ascending=False).head(5).iterrows()
        ]
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reviews", nargs="+")
    data = load(parser.parse_args().reviews)
    hidden = medicine_words(data)
    unique = data[~data["copy"]].copy()
    unique["input"] = [hide_medicines(text, hidden) for text in unique.text]
    unique = unique[unique.input.str.split().str.len() >= 3]
    test = np.random.default_rng(0).random(len(unique)) < 0.2

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True, max_features=WORDS, token_pattern=r"[a-z']+")
    train_x = vectorizer.fit_transform(unique.input[~test])
    model = SGDClassifier(loss="log_loss", alpha=2e-6, max_iter=15, n_jobs=-1, random_state=0, class_weight="balanced")
    model.fit(train_x, unique.condition[~test])
    scores = model.decision_function(vectorizer.transform(unique.input[test]))
    order = np.argsort(-scores, axis=1)
    right = model.classes_[order[:, :3]] == unique.condition[test].to_numpy()[:, None]
    results = {
        "reviews_in_file": int(len(data)),
        "unique_reviews": int(len(unique)),
        "training_reviews": int((~test).sum()),
        "test_reviews": int(test.sum()),
        "conditions": len(model.classes_),
        "right_condition_first_percent": round(float(right[:, 0].mean()) * 100, 1),
        "right_condition_in_top_3_percent": round(float(right.any(1).mean()) * 100, 1),
        "always_guessing_the_most_common_percent": round(float((unique.condition[test] == unique.condition[~test].mode()[0]).mean()) * 100, 1),
    }
    MODEL.mkdir(exist_ok=True)
    words = sorted(vectorizer.vocabulary_, key=vectorizer.vocabulary_.get)
    np.savez_compressed(MODEL / "weights.npz", weights=model.coef_.astype(np.float16), bias=model.intercept_.astype(np.float32), idf=vectorizer.idf_.astype(np.float32))
    info = {"words": words, "conditions": model.classes_.tolist(), "medicine_words": sorted(hidden), "medicines": rank_medicines(data)}
    (MODEL / "info.json").write_text(json.dumps(info, separators=(",", ":")))
    (MODEL / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
