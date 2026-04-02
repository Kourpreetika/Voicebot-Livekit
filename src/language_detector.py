"""Language detection for English, Hindi, and optional third language (text-based)."""

from __future__ import annotations

import re
from typing import Literal

from langdetect import LangDetectException, detect

LangCode = Literal["en", "hi", "und"]

# Devanagari block — strong signal for Hindi (and related languages).
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")


def detect_language(text: str, third_code: str | None = None) -> LangCode:
    """
    Detect primary language from user text. Short or ambiguous input falls back to 'und'.
    """
    cleaned = (text or "").strip()
    if len(cleaned) < 3:
        return "und"

    if _DEVANAGARI_RE.search(cleaned):
        return "hi"

    try:
        code = detect(cleaned)
    except LangDetectException:
        return "und"

    if code.startswith("en"):
        return "en"
    if code.startswith("hi"):
        return "hi"
    if third_code and code.startswith(third_code):
        return "en"

    # Romanized Hindi often misclassified; n-grams are imperfect — bias to English for Latin.
    if code in {"mr", "ne", "bh"} and not _DEVANAGARI_RE.search(cleaned):
        return "en"

    return "und"


def language_instruction(code: LangCode) -> str:
    """Ephemeral hint for the LLM on which language to prefer for the reply."""
    if code == "hi":
        return "User is using Hindi. Reply in natural Hindi unless they asked for English."
    if code == "en":
        return "User is using English. Reply in clear Indian English unless they asked for Hindi."
    return "Ask briefly whether they prefer English or Hindi if unclear."
