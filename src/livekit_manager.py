"""Build LiveKit `AgentSession` with STT, LLM, TTS, VAD, and turn detection."""

from __future__ import annotations

from typing import Any

from livekit.agents import AgentSession, JobProcess, inference
from livekit.plugins import silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from llm_processor import build_llm
from stt_engine import build_stt
from tts_engine import build_tts


def build_session(
    *,
    openai_model: str,
    voice_en_in: str,
    voice_hi: str,
    vad: Any,
) -> AgentSession:
    stt = build_stt()
    llm = build_llm(model_id=openai_model)
    try:
        tts = build_tts(voice_en_in=voice_en_in, voice_hi=voice_hi)
    except RuntimeError:
        # Assignment demo fallback when ElevenLabs voices are not set (Cartesia via inference)
        tts = inference.TTS(
            model="cartesia/sonic-3",
            voice="9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
        )

    return AgentSession(
        stt=stt,
        llm=llm,
        tts=tts,
        vad=vad,
        turn_detection=MultilingualModel(),
        preemptive_generation=True,
    )


def load_vad(proc: JobProcess) -> None:
    proc.userdata["vad"] = silero.VAD.load()
