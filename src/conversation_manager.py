"""Conversation state, JSONL audit logging, and basic analytics."""

from __future__ import annotations

import json
import logging
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

logger = logging.getLogger("voicebot.conversation")

Role = Literal["user", "assistant", "system"]


@dataclass
class ConversationContext:
    conversation_id: str
    current_language: str
    language_history: list[str] = field(default_factory=list)
    user_intent: str = ""
    entities_extracted: dict[str, Any] = field(default_factory=dict)
    scenario: str = "sales"
    conversation_start_time: float = field(default_factory=time.time)
    turn_count: int = 0
    sentiment: Literal["positive", "neutral", "negative"] = "neutral"
    sentiment_history: list[Literal["positive", "neutral", "negative"]] = field(
        default_factory=list
    )
    topic_categories: list[str] = field(default_factory=list)
    turn_latencies_ms: list[float] = field(default_factory=list)
    conversation_history: list[dict[str, str]] = field(default_factory=list)

    def to_json_dict(self) -> dict[str, Any]:
        return asdict(self)


class ConversationManager:
    """Per-session manager: logs each turn and aggregates analytics."""

    def __init__(self, scenario: str, log_dir: Path | None = None) -> None:
        self.ctx = ConversationContext(
            conversation_id=str(uuid.uuid4()),
            current_language="en",
            scenario=scenario,
        )
        self._log_dir = log_dir or Path(__file__).resolve().parents[1] / "logs"
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._file = self._log_dir / f"{self.ctx.conversation_id}.jsonl"

    def set_language(self, lang: str) -> None:
        if lang == self.ctx.current_language:
            return
        self.ctx.language_history.append(self.ctx.current_language)
        self.ctx.current_language = lang

    def append_turn(
        self,
        role: Role,
        content: str,
        *,
        language: str | None = None,
        meta: dict[str, Any] | None = None,
    ) -> None:
        self.ctx.turn_count += 1
        entry = {
            "ts": time.time(),
            "conversation_id": self.ctx.conversation_id,
            "role": role,
            "content": content,
            "language": language or self.ctx.current_language,
            "turn": self.ctx.turn_count,
            "scenario": self.ctx.scenario,
        }
        if meta:
            entry["meta"] = meta
        line = json.dumps(entry, ensure_ascii=False)
        with self._file.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        logger.info("turn_logged %s", line[:500])
        self.ctx.conversation_history.append(
            {
                "role": role,
                "content": content,
                "language": language or self.ctx.current_language,
            }
        )

    def update_sentiment_from_user_text(self, text: str) -> None:
        sentiment = _infer_sentiment(text)
        self.ctx.sentiment = sentiment
        self.ctx.sentiment_history.append(sentiment)

    def record_topic(self, category: str) -> None:
        if category not in self.ctx.topic_categories:
            self.ctx.topic_categories.append(category)

    def analytics_summary(self) -> dict[str, Any]:
        duration_s = max(0.0, time.time() - self.ctx.conversation_start_time)
        avg_latency = (
            round(sum(self.ctx.turn_latencies_ms) / len(self.ctx.turn_latencies_ms), 2)
            if self.ctx.turn_latencies_ms
            else None
        )
        return {
            "conversation_id": self.ctx.conversation_id,
            "duration_seconds": round(duration_s, 2),
            "turn_count": self.ctx.turn_count,
            "language_switches": len(self.ctx.language_history),
            "language_history": list(self.ctx.language_history),
            "final_language": self.ctx.current_language,
            "topic_categories": list(self.ctx.topic_categories),
            "scenario": self.ctx.scenario,
            "sentiment": self.ctx.sentiment,
            "sentiment_history": self.ctx.sentiment_history,
            "turn_latencies_ms": self.ctx.turn_latencies_ms,
            "avg_turn_latency_ms": avg_latency,
            "conversation_summary": self._generate_conversation_summary(),
        }

    def add_turn_latency_ms(self, value_ms: float) -> None:
        if value_ms >= 0:
            self.ctx.turn_latencies_ms.append(round(value_ms, 2))

    def write_session_end(self) -> None:
        summary = self.analytics_summary()
        path = self._log_dir / f"{self.ctx.conversation_id}_summary.json"
        path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        logger.info("session_summary %s", summary)

    def _generate_conversation_summary(self) -> str:
        """
        Build a compact summary from the first few user intents and outcome signals.
        """
        user_msgs = [
            x["content"].strip()
            for x in self.ctx.conversation_history
            if x.get("role") == "user" and x.get("content", "").strip()
        ]
        if not user_msgs:
            return "No user turns captured."

        first_points = user_msgs[:3]
        points = "; ".join(first_points)
        return (
            f"User discussed: {points}. "
            f"Scenario={self.ctx.scenario}, final_language={self.ctx.current_language}, "
            f"sentiment={self.ctx.sentiment}, turns={self.ctx.turn_count}."
        )


def _infer_sentiment(text: str) -> Literal["positive", "neutral", "negative"]:
    n = (text or "").lower()
    if any(x in n for x in ("great", "good", "thanks", "बहुत अच्छा", "धन्यवाद")):
        return "positive"
    if any(x in n for x in ("bad", "worst", "hate", "खराब", "बेकार")):
        return "negative"
    return "neutral"
