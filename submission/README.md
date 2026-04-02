# LiveKit Multilingual Voicebot (Screening Project)

This project implements a multilingual voice assistant using **LiveKit Agents**. It supports **English + Hindi** by default, with optional third-language hints.

## Scenario

Set `SCENARIO` to one of:

`presale` (Presale discovery bot)  
`sales` (Product pitch education bot)  
`marketing` (Lead nurturing bot)

The bot enforces scenario boundaries (no pricing/legal/contract/order handling).

## Prerequisites

- Python `3.10+`
- A LiveKit Cloud project (or self-hosted LiveKit server)
- API keys for your STT/LLM/TTS providers
- (Recommended) ElevenLabs voice IDs for Indian English + Hindi

## Configure

1. Copy `.env.example` to `.env.local`
2. Fill in:
   - `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
   - `OPENAI_API_KEY` (used by the LLM via LiveKit Inference)
   - `ELEVENLABS_VOICE_EN_IN` (Indian English voice)
   - `ELEVENLABS_VOICE_HI` (Hindi voice)

## Run locally

### Development (connects to LiveKit and enables hot reload)

```powershell
python -u src/main.py dev
```

### Console mode (local audio input/output)

```powershell
python -u src/main.py console
```

## Logs & Conversation Audit Trail

Conversation turns and a per-session JSONL audit trail are written to `logs/`.
Session summaries include turn counts, language-switch history, and approximate turn latency metrics.
Session summaries now also include heuristic sentiment tracking and an auto-generated conversation summary paragraph.

## Evaluation Artifacts

Use these docs for final screening submission:

- `docs/EVALUATION.md` - rubric-style checklist and metrics table
- `docs/TEST_CONVERSATIONS.md` - ready-to-run test scripts (English/Hindi/scope)

Generate an aggregated final report from session summaries:

```powershell
python tools/generate_report.py
```

This writes `docs/FINAL_REPORT.md`.

Build a full submission bundle (runs tests + report + collects artifacts):

```powershell
python tools/prepare_submission.py
```

This writes everything into `submission/` with a `MANIFEST.txt`.

## Tests

Unit tests cover the deterministic parts (language detection heuristics and scope redirect checks):

```powershell
pytest -q
```

