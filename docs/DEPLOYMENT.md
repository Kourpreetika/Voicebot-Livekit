# Deployment

## Local
1. Configure `.env.local`.
2. Start worker:
   - `python -u src/main.py start`

## Docker
1. Build:
   - `docker build -t voicebot-screening .`
2. Run with env vars:
   - `docker run --rm -it -e LIVEKIT_URL=... -e LIVEKIT_API_KEY=... -e LIVEKIT_API_SECRET=... -e OPENAI_API_KEY=... -e SCENARIO=sales voicebot-screening`

## LiveKit Cloud
Use LiveKit agent deployment flow and set entry command to:
- `python -u src/main.py start`
