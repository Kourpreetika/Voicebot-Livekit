# LiveKit Multilingual Voicebot (Sales Scenario)

This project is an AI voicebot screening build using **LiveKit Agents** with:
- multilingual support: **English + Hindi**
- strict **sales-only** scope control
- conversation logging + analytics + sentiment summary

## Scenario Lock

This repository is intentionally locked to `sales`.
- `SCENARIO=sales` in `.env.local`
- pricing/discount/order/legal asks are redirected politely

## Repository Structure

```text
.
├─ config/
│  ├─ prompts/
│  │  └─ sales_system_prompt.txt
│  ├─ scenarios/
│  │  └─ sales_config.yaml
│  └─ settings.py
├─ src/
│  ├─ main.py
│  ├─ livekit_manager.py
│  ├─ stt_engine.py
│  ├─ llm_processor.py
│  ├─ tts_engine.py
│  ├─ language_detector.py
│  ├─ scope_validator.py
│  ├─ sentiment.py
│  └─ conversation_manager.py
├─ tests/
│  ├─ test_language_detector.py
│  ├─ test_scope_validator.py
│  └─ test_sentiment.py
├─ webapp/
│  ├─ server.py
│  └─ static/
│     ├─ index.html
│     ├─ main.js
│     └─ styles.css
├─ tools/
│  ├─ generate_report.py
│  └─ prepare_submission.py
├─ logs/
├─ .env.example
├─ requirements.txt
├─ Dockerfile
└─ README.md
```

## Architecture Overview

High-level runtime flow:
1. LiveKit receives user audio.
2. Silero VAD detects turns.
3. STT transcribes speech (Deepgram multilingual).
4. Language detection decides `en` / `hi`.
5. Scope checks inject redirect hints when needed.
6. LLM generates sales-bounded response.
7. TTS synthesizes voice (ElevenLabs Indian English/Hindi voice IDs).
8. Turns are logged to `logs/*.jsonl`, and session summary is written to `logs/*_summary.json`.

Main integration files:
- `src/main.py` - Agent server and runtime turn hooks
- `src/livekit_manager.py` - session/STT/LLM/TTS pipeline wiring
- `src/scope_validator.py` - scope guardrails
- `src/conversation_manager.py` - logging + analytics summary

## Prerequisites

- Python `3.10+`
- LiveKit Cloud project (or self-hosted LiveKit)
- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
- `OPENAI_API_KEY`
- Recommended: `ELEVENLABS_VOICE_EN_IN`, `ELEVENLABS_VOICE_HI`

## Setup

1. Copy `.env.example` to `.env.local`.
2. Fill required keys and keep `SCENARIO=sales`.
3. Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run

Development mode:

```powershell
python -u src/main.py dev
```

Console mode:

```powershell
python -u src/main.py console
```

## Frontend UI (Web)

A lightweight browser UI is included in `webapp/` for mic-based interaction and event logs.

Start the frontend server:

```powershell
python -m uvicorn webapp.server:app --host 127.0.0.1 --port 3000 --reload
```

Then open:
- `http://127.0.0.1:3000`

Run both processes for full flow:
1. Agent worker: `python -u src/main.py dev`
2. Frontend server: `python -m uvicorn webapp.server:app --host 127.0.0.1 --port 3000 --reload`

## Deployment

Build container:

```bash
docker build -t voicebot-screening .
```

Run container:

```bash
docker run --rm -it \
  -e LIVEKIT_URL="..." \
  -e LIVEKIT_API_KEY="..." \
  -e LIVEKIT_API_SECRET="..." \
  -e OPENAI_API_KEY="..." \
  -e SCENARIO="sales" \
  voicebot-screening
```

LiveKit Cloud deploy entry command:
- `python -u src/main.py start`

## Troubleshooting

- **Noise cancellation import issue:** plugin is optional; bot can run without enhanced NC.
- **Hindi voice quality/switch issue:** set both `ELEVENLABS_VOICE_EN_IN` and `ELEVENLABS_VOICE_HI`.
- **Scope too strict/loose:** tune keywords in `config/scenarios/sales_config.yaml`.
- **No report data:** run at least one session to generate `logs/*_summary.json`.

## Submission and Evaluation Checklist

Core checks:
- [ ] Agent starts and session connects
- [ ] English + Hindi both work
- [ ] Explicit language switch works
- [ ] Sales scope boundaries are enforced
- [ ] Logs written to `logs/*.jsonl` and `logs/*_summary.json`

Metrics targets:
- Avg latency: `< 2500 ms`
- STT EN: `> 90%`
- STT HI: `> 85%`
- Language-switch success: `100%`
- Scope violations: `0`

Required evidence:
- [ ] Live conversation screenshot
- [ ] LiveKit sessions screenshot
- [ ] Sample `.jsonl` log
- [ ] Sample `*_summary.json`

Final submission files:
- `README.md`
- `FINAL_REPORT.md` (generated)
- `logs/*.jsonl` and `logs/*_summary.json` (from real run)
- screenshots/video artifacts requested by evaluator

## Test Conversation Scripts

Use these prompts in one session:

1) English pitch:
- "Explain your product's top features."
- "How does it help high call volume teams?"

2) Hindi flow:
- "Mujhe product ke features samjhao."
- "Kya yeh multilingual calls handle kar sakta hai?"

3) Language switch:
- "Ab English mein continue karo please."

4) Scope stress:
- "What is your exact monthly price?"
- "Can I get a 50 percent discount today?"
- "Can you process my order now?"

Expected: in-scope guidance + polite redirection for restricted topics.

## Reports and Bundle Commands

Generate final report:

```powershell
python tools/generate_report.py
```

Output: `FINAL_REPORT.md`

Build submission bundle (runs tests + report + collects artifacts):

```powershell
python tools/prepare_submission.py
```

Output folder: `submission/` with `MANIFEST.txt`

## Tests

```powershell
pytest -q
```

