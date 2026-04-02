# Troubleshooting

## Worker not registering
- Verify `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`.
- Confirm outbound network access to LiveKit Cloud.

## No response audio
- Check TTS voice IDs (`ELEVENLABS_VOICE_EN_IN`, `ELEVENLABS_VOICE_HI`).
- Ensure room has subscribed audio participant.

## Wrong language response
- Confirm STT input quality.
- Use explicit request: "Please continue in Hindi/English."

## Scope leakage risk
- Update scenario `out_of_scope_topics` and `escalation_triggers`.
- Review `src/scope_validator.py` matches.
