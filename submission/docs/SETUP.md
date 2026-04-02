# Setup Guide

## 1. LiveKit credentials

Create a LiveKit Cloud project, then set these in `.env.local`:

- `LIVEKIT_URL`
- `LIVEKIT_API_KEY`
- `LIVEKIT_API_SECRET`

## 2. Scenario selection

Choose one:

- `SCENARIO=presale`
- `SCENARIO=sales`
- `SCENARIO=marketing`

Prompts and allowed/out-of-scope topic lists are in:

- `config/prompts/*_system_prompt.txt`
- `config/scenarios/*_config.yaml`

## 3. Provider keys

- `OPENAI_API_KEY`: required by the LLM (via LiveKit Inference)
- `ELEVENLABS_VOICE_EN_IN` and `ELEVENLABS_VOICE_HI`: used for Indian-accented TTS

If ElevenLabs voice IDs are missing, the code falls back to a Cartesia TTS voice.

## 4. Run

```powershell
python -u src/main.py dev
```

