# Architecture

## Voice Pipeline
1. User audio enters LiveKit room.
2. VAD detects turn boundaries.
3. STT transcribes speech (EN/HI).
4. Language detector sets active language.
5. Scope validator checks policy boundaries.
6. LLM generates in-scope response.
7. TTS synthesizes response audio.
8. Logs and analytics are persisted.

## Key Components
- `src/main.py`: agent entrypoint and orchestration.
- `src/livekit_manager.py`: session pipeline wiring.
- `src/scope_validator.py`: scope enforcement.
- `src/conversation_manager.py`: state, logs, analytics.
