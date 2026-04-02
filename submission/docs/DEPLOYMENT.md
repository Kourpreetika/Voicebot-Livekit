# Deployment

## Docker (container build)

```bash
docker build -t voicebot-screening .
```

Then run with environment variables:

```bash
docker run --rm -it \
  -e LIVEKIT_URL="..." \
  -e LIVEKIT_API_KEY="..." \
  -e LIVEKIT_API_SECRET="..." \
  -e OPENAI_API_KEY="..." \
  -e SCENARIO="presale" \
  voicebot-screening
```

## LiveKit Cloud deployment (recommended)

LiveKit has a `lk` CLI flow to register an agent from your repository/container.
Follow the LiveKit docs for `lk agent create`, and point it at this agent entry command:

`python -u src/main.py start`

Note: the exact command/mode can vary depending on how you deploy (container vs build-from-source).

