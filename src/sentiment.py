"""Simple rule-based sentiment utility for EN/HI text."""

from __future__ import annotations

import re
from typing import Literal

Sentiment = Literal["positive", "neutral", "negative"]

_POSITIVE_MARKERS = {
    "great",
    "good",
    "awesome",
    "helpful",
    "excellent",
    "thanks",
    "thank you",
    "perfect",
    "nice",
    "बहुत अच्छा",
    "धन्यवाद",
    "शानदार",
    "बढ़िया",
}

_NEGATIVE_MARKERS = {
    "bad",
    "poor",
    "worst",
    "useless",
    "frustrated",
    "angry",
    "terrible",
    "hate",
    "not helpful",
    "बेकार",
    "खराब",
    "निराश",
    "गुस्सा",
}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def infer_sentiment(text: str) -> Sentiment:
    """
    Heuristic sentiment classifier intended for analytics, not policy decisions.
    """
    n = _normalize(text)
    if not n:
        return "neutral"

    pos_hits = sum(1 for t in _POSITIVE_MARKERS if t in n)
    neg_hits = sum(1 for t in _NEGATIVE_MARKERS if t in n)
    if pos_hits > neg_hits:
        return "positive"
    if neg_hits > pos_hits:
        return "negative"
    return "neutral"

