# Voicebot Screening Project

LiveKit multilingual voicebot implementation matching the assignment submission template.

## Repository Structure

```text
voicebot-screening-project/
├── src/
│   ├── main.py
│   ├── livekit_manager.py
│   ├── stt_engine.py
│   ├── llm_processor.py
│   ├── tts_engine.py
│   ├── language_detector.py
│   ├── conversation_manager.py
│   └── scope_validator.py
├── config/
│   ├── scenarios/
│   │   ├── presale_config.yaml
│   │   ├── sales_config.yaml
│   │   └── marketing_config.yaml
│   ├── prompts/
│   │   ├── presale_system_prompt.txt
│   │   ├── sales_system_prompt.txt
│   │   └── marketing_system_prompt.txt
│   └── settings.py
├── tests/
│   ├── test_stt.py
│   ├── test_llm.py
│   ├── test_language_switching.py
│   └── test_scope_validation.py
├── logs/
│   └── .gitkeep
├── docs/
│   ├── ARCHITECTURE.md
│   ├── SETUP.md
│   ├── DEPLOYMENT.md
│   └── TROUBLESHOOTING.md
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

## Setup

1. Copy `.env.example` to `.env.local`.
2. Fill required credentials.
3. Install dependencies: `pip install -r requirements.txt`.
4. Start the agent: `python -u src/main.py dev`.

## Notes

- Supports scenario selection via `SCENARIO` (`presale`, `sales`, `marketing`).
- Supports bilingual conversation flow (English/Hindi).
- Includes scope validation, logging, and analytics summary output.

