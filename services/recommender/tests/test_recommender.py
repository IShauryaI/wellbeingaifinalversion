import json
import os
import time
from pathlib import Path

import jwt
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("JWT_SECRET", "test-secret-that-is-long-enough-for-hs256")

from app.main import app  # noqa: E402
from app.recommender import get_recommender  # noqa: E402

client = TestClient(app)


def headers(role="patient", seconds=60, secret=None):
    claims = {"sub": "1", "role": role, "exp": int(time.time()) + seconds}
    return {"Authorization": "Bearer " + jwt.encode(claims, secret or os.environ["JWT_SECRET"], algorithm="HS256")}


def ask(text, allergies="", **who):
    return client.post("/suggest", json={"symptoms": text, "allergies": allergies}, headers=headers(**who))


@pytest.mark.parametrize(
    "text, condition",
    [
        ("I have trouble falling asleep and wake up at 3am every night", "Insomnia"),
        ("red pimples on my face and chin that will not go away", "Acne"),
        ("heartburn after every meal and acid in my throat", "GERD"),
        ("I want to stop smoking but the cravings are strong", "Smoking Cessation"),
    ],
)
def test_finds_the_condition(text, condition):
    answer = ask(text).json()
    assert condition in [c["condition"] for c in answer["conditions"]]
    assert "not medical advice" in answer["notice"]


@pytest.mark.parametrize("text", ["I have chest pain and my arm is numb", "I want to end my life", "she is unconscious"])
def test_emergencies_get_no_medicines(text):
    answer = ask(text).json()
    assert answer["urgent"] and answer["conditions"] == []
    assert "emergency" in answer["notice"]


def test_never_lists_tightly_controlled_medicines():
    names = " ".join(m["name"] for group in get_recommender().medicines.values() for m in group).lower()
    for word in ("codone", "morphine", "fentanyl", "xanax", "zolam", "zepam", "adderall", "amphetamine", "demerol", "ambien", "zolpidem", "oxybate", "tramadol"):
        assert word not in names
    assert get_recommender().medicines["Pain"] == []


def test_leaves_out_medicines_the_person_is_allergic_to():
    text = "red pimples on my face and chin that will not go away"
    first = ask(text).json()["conditions"][0]["medicines"][0]["name"]
    assert first not in json.dumps(ask(text, allergies=first).json())


def test_needs_a_valid_patient_token():
    body = {"symptoms": "I cannot sleep at night"}
    assert client.post("/suggest", json=body).status_code == 401
    assert ask("I cannot sleep", seconds=-1).status_code == 401
    assert ask("I cannot sleep", secret="another-secret-that-is-long-enough-to-use").status_code == 401
    assert ask("I cannot sleep", role="pharma_rep").status_code == 403


def test_empty_and_unknown_text():
    assert ask("").status_code == 422
    assert ask("zzzz qqqq").json()["conditions"] == []


def test_saved_result_meets_the_goal():
    results = json.loads((Path(__file__).parents[1] / "model" / "results.json").read_text())
    assert results["right_condition_in_top_3_percent"] >= 80
