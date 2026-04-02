# Architecture Overview

## High-level flow

1. LiveKit receives inbound audio from the user.
2. VAD (silero) detects turn boundaries.
3. STT converts speech to text (Deepgram multilingual model).
4. Language detection chooses `en` vs `hi` (and can bias a third language).
5. `ScopeValidator` applies lightweight boundary checks and supplies redirect instructions.
6. LLM generates the next assistant response using:
   - scenario system prompt
   - per-turn language/context hints
7. TTS synthesizes speech using Indian-accent voices (ElevenLabs), streamed back via LiveKit.
8. Each turn is logged to `logs/<conversation_id>.jsonl`, plus an end-of-session summary.

## LiveKit integration

The project is built around:

- `src/main.py`: `AgentServer` + `VoicebotAgent`
- `src/livekit_manager.py`: `AgentSession` pipeline wiring
- LiveKit pipeline hook:
  - `on_user_turn_completed`: update language + log + inject scope hints
  - `llm_node`: post-check assistant text for obvious scope leakage

