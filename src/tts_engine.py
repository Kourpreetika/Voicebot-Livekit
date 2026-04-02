"""Text-to-speech factory (ElevenLabs multilingual for Indian English + Hindi)."""

from __future__ import annotations

import os

from livekit.agents import inference

# ElevenLabs multilingual flash — supports Hindi and English; voice choice drives accent.
_DEFAULT_MODEL = "elevenlabs/eleven_flash_v2_5"


def build_tts(voice_en_in: str, voice_hi: str) -> inference.TTS:
    """
    Build TTS with an ElevenLabs multilingual voice.

    We intentionally do not force the TTS `language` parameter so the provider can
    infer pronunciation from the reply text (English vs Hindi).
    """
    voice = voice_en_in or os.getenv("ELEVENLABS_VOICE_EN_IN") or voice_hi
    if not voice:
        # Fallback: Cartesia (assignment prefers Indian accent — user should set ElevenLabs IDs)
        raise RuntimeError(
            "Set ELEVENLABS_VOICE_EN_IN and ELEVENLABS_VOICE_HI for Indian English and Hindi voices."
        )
    # Do not force language here: the provider can infer from the text.
    return inference.TTS(model=_DEFAULT_MODEL, voice=voice)


def build_tts_for_language(
    lang: str,
    voice_en_in: str,
    voice_hi: str,
) -> inference.TTS:
    """Construct a TTS instance for a specific BCP-47 style language code."""
    if lang == "hi":
        v = voice_hi or voice_en_in
        return inference.TTS(model=_DEFAULT_MODEL, voice=v)
    v = voice_en_in or voice_hi
    return inference.TTS(model=_DEFAULT_MODEL, voice=v)
