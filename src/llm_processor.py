"""LLM factory (OpenAI via LiveKit Inference)."""

from __future__ import annotations

from livekit.agents import inference


def build_llm(model_id: str = "gpt-4o-mini") -> inference.LLM:
    mid = model_id if "/" in model_id else f"openai/{model_id}"
    return inference.LLM(model=mid)
