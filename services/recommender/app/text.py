"""Clean up text and spot words that need urgent help. Shared by training and the service."""

import html
import re

URGENT = re.compile(
    r"\b(chest pain|can'?t breathe|cannot breathe|trouble breathing|difficulty breathing|suicid\w*|"
    r"kill(ing)? myself|end my life|overdos\w*|unconscious|passed out|stroke|seizure|severe bleeding|"
    r"face droop\w*|coughing (up )?blood|vomiting blood)\b",
    re.I,
)


def clean(text: str) -> str:
    return " ".join(re.findall(r"[a-z']+", html.unescape(text).lower()))


def hide_medicines(text: str, medicine_words: set) -> str:
    """Remove medicine names, so the model must learn from the description itself."""
    return " ".join(word for word in clean(text).split() if word not in medicine_words)


def is_urgent(text: str) -> bool:
    return bool(URGENT.search(text))
