"""Generate a submission-friendly report from `logs/` session files."""

from __future__ import annotations

import json
from pathlib import Path
from statistics import mean
from typing import Any


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _collect_summaries(log_dir: Path) -> list[dict[str, Any]]:
    summaries: list[dict[str, Any]] = []
    for f in sorted(log_dir.glob("*_summary.json")):
        try:
            summaries.append(_read_json(f))
        except Exception:
            # Skip malformed files so one bad log doesn't block reporting.
            continue
    return summaries


def _build_markdown(summaries: list[dict[str, Any]]) -> str:
    if not summaries:
        return (
            "# Voicebot Evaluation Report\n\n"
            "No `*_summary.json` files found in `logs/`.\n"
            "Run at least one session, then rerun this script.\n"
        )

    total_sessions = len(summaries)
    scenarios = sorted({str(s.get("scenario", "unknown")) for s in summaries})
    avg_latency_vals = [
        float(s["avg_turn_latency_ms"])
        for s in summaries
        if s.get("avg_turn_latency_ms") is not None
    ]
    avg_latency = round(mean(avg_latency_vals), 2) if avg_latency_vals else None
    total_turns = sum(int(s.get("turn_count", 0)) for s in summaries)
    total_switches = sum(int(s.get("language_switches", 0)) for s in summaries)
    sentiments: dict[str, int] = {"positive": 0, "neutral": 0, "negative": 0}
    for s in summaries:
        sentiments[str(s.get("sentiment", "neutral"))] = (
            sentiments.get(str(s.get("sentiment", "neutral")), 0) + 1
        )

    lines = [
        "# Voicebot Evaluation Report",
        "",
        "## Aggregate Metrics",
        f"- Sessions analyzed: **{total_sessions}**",
        f"- Scenarios found: **{', '.join(scenarios)}**",
        f"- Total turns: **{total_turns}**",
        f"- Total language switches: **{total_switches}**",
        f"- Average turn latency: **{avg_latency if avg_latency is not None else 'N/A'} ms**",
        (
            f"- Session sentiment distribution: "
            f"positive={sentiments.get('positive', 0)}, "
            f"neutral={sentiments.get('neutral', 0)}, "
            f"negative={sentiments.get('negative', 0)}"
        ),
        "",
        "## Session Summaries",
        "",
    ]

    for idx, s in enumerate(summaries, start=1):
        lines.extend(
            [
                f"### Session {idx}: `{s.get('conversation_id', 'unknown')}`",
                f"- Duration: {s.get('duration_seconds', 'N/A')} s",
                f"- Turns: {s.get('turn_count', 'N/A')}",
                f"- Language switches: {s.get('language_switches', 'N/A')}",
                f"- Final language: {s.get('final_language', 'N/A')}",
                f"- Avg turn latency: {s.get('avg_turn_latency_ms', 'N/A')} ms",
                f"- Sentiment: {s.get('sentiment', 'N/A')}",
                f"- Summary: {s.get('conversation_summary', 'N/A')}",
                "",
            ]
        )

    return "\n".join(lines)


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    log_dir = project_root / "logs"
    out_path = project_root / "docs" / "FINAL_REPORT.md"

    summaries = _collect_summaries(log_dir)
    report_md = _build_markdown(summaries)
    out_path.write_text(report_md, encoding="utf-8")
    print(f"Report generated: {out_path}")


if __name__ == "__main__":
    main()

