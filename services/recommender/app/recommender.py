"""Find the likely condition from a description, then list medicines patients rated well for it."""

import json
import math
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

from app.text import hide_medicines, is_urgent

MODEL = Path(__file__).resolve().parents[1] / "model"


class Recommender:
    def __init__(self, folder: Path = MODEL):
        info = json.loads((folder / "info.json").read_text())
        arrays = np.load(folder / "weights.npz")
        self.position = {word: i for i, word in enumerate(info["words"])}
        self.conditions, self.medicines = info["conditions"], info["medicines"]
        self.hidden = set(info["medicine_words"])
        self.weights, self.bias, self.idf = arrays["weights"].astype(np.float32), arrays["bias"], arrays["idf"]

    def scores(self, text: str) -> np.ndarray | None:
        words = hide_medicines(text, self.hidden).split()
        counts = Counter(words + [f"{a} {b}" for a, b in zip(words, words[1:])])
        known = {self.position[term]: n for term, n in counts.items() if term in self.position}
        if len(known) < 2:
            return None
        places = np.fromiter(known, int)
        values = np.array([1 + math.log(n) for n in known.values()]) * self.idf[places]
        return self.weights[:, places] @ (values / np.linalg.norm(values)) + self.bias

    def suggest(self, text: str, allergies: str = "") -> dict:
        if is_urgent(text):
            return {"urgent": True, "conditions": []}
        scores = self.scores(text)
        if scores is None:
            return {"urgent": False, "conditions": []}
        avoid = {word.strip().lower() for word in allergies.replace(";", ",").split(",") if len(word.strip()) > 2}
        found = []
        for i in np.argsort(-scores)[:3]:
            name = self.conditions[i]
            medicines = [m for m in self.medicines[name] if not any(word in m["name"].lower() for word in avoid)]
            found.append({"condition": name, "medicines": medicines[:3]})
        return {"urgent": False, "conditions": found}


@lru_cache(maxsize=1)
def get_recommender() -> Recommender:
    return Recommender()
