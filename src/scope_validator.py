"""Scope validation helpers: keywords, escalation checks, canned redirects."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass
class ScopeResult:
    """allowed=False means the text matches an out-of-scope / escalation pattern."""

    allowed: bool
    reason: str | None = None


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


class ScopeValidator:
    """Validates user/assistant text against scenario YAML rules."""

    def __init__(self, scenario_yaml: dict[str, Any]) -> None:
        self._escalation = [
            str(x).lower() for x in scenario_yaml.get("escalation_triggers", [])
        ]
        self._out_topics = [
            str(x).lower() for x in scenario_yaml.get("out_of_scope_topics", [])
        ]
        self._redirect = str(scenario_yaml.get("redirect_phrase", "")).strip()

    @property
    def redirect_phrase(self) -> str:
        return self._redirect

    @staticmethod
    def _topic_to_match_keywords(topic: str) -> list[str]:
        """
        Convert identifiers from YAML into rough text-match keywords.

        Example:
          pricing_payment_terms -> ["pricing", "payment", "terms", "pricing payment terms"]
        """
        t = (topic or "").lower().strip()
        if not t:
            return []
        # turn snake_case into searchable pieces
        parts = [p for p in re.split(r"[_\-\s]+", t) if len(p) >= 3]
        keywords: list[str] = []
        keywords.extend(parts)
        if len(parts) >= 2:
            keywords.append(" ".join(parts))
        return list(dict.fromkeys(keywords))  # stable unique

    def _user_text_matches_any(self, text: str, topics: list[str]) -> ScopeResult:
        n = _normalize(text)
        if not n:
            return ScopeResult(True)
        for topic in topics:
            for kw in self._topic_to_match_keywords(topic):
                if kw and kw in n:
                    return ScopeResult(False, f"topic_match:{kw}")
        return ScopeResult(True, None)

    def user_hits_escalation_topic(self, text: str) -> ScopeResult:
        """Detect likely out-of-scope user asks (pricing, legal, etc.)."""
        return self._user_text_matches_any(text, self._escalation)

    def user_is_out_of_scope(self, text: str) -> ScopeResult:
        """Detect likely out-of-scope user requests using out_of_scope_topics."""
        return self._user_text_matches_any(text, self._out_topics)

    def assistant_leaks_scope(self, text: str) -> ScopeResult:
        """
        Lightweight check for obvious out-of-scope commitments (not a full safety model).
        """
        n = _normalize(text)
        risky = (
            "20% off",
            "50% discount",
            "guaranteed price",
            "legal advice",
            "sign the contract today",
        )
        for phrase in risky:
            if phrase in n:
                return ScopeResult(False, phrase)
        return ScopeResult(True, None)
