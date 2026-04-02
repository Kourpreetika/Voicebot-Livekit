# Setup

1. Create and activate Python 3.10+ virtual environment.
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Copy `.env.example` to `.env.local`.
4. Fill required values:
   - `LIVEKIT_URL`
   - `LIVEKIT_API_KEY`
   - `LIVEKIT_API_SECRET`
   - `OPENAI_API_KEY`
   - `ELEVENLABS_VOICE_EN_IN`
   - `ELEVENLABS_VOICE_HI`
   - `SCENARIO` (`presale` / `sales` / `marketing`)
5. Run:
   - `python -u src/main.py dev`
