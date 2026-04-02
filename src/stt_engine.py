"""Speech-to-text factory (Deepgram multilingual via LiveKit Inference)."""

from __future__ import annotations

from livekit.agents import inference


def build_stt() -> inference.STT:
    """Streaming STT for English + Hindi (multi model)."""
    return inference.STT(model="deepgram/nova-3", language="multi")
