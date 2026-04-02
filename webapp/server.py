"""Simple frontend server for LiveKit voicebot UI."""

from __future__ import annotations

import os
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from livekit import api
from pydantic import BaseModel

from config.settings import AppSettings


class TokenRequest(BaseModel):
    participant_name: str | None = None
    room_name: str = "sales-voicebot-room"


def _build_token(room_name: str, participant_name: str) -> str:
    settings = AppSettings()
    token = (
        api.AccessToken(settings.livekit_api_key, settings.livekit_api_secret)
        .with_identity(participant_name)
        .with_name(participant_name)
        .with_grants(
            api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
            )
        )
    )
    return token.to_jwt()


def create_app() -> FastAPI:
    app = FastAPI(title="Voicebot Frontend Server", version="1.0.0")
    static_dir = Path(__file__).parent / "static"
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

    @app.get("/api/config")
    async def get_config() -> JSONResponse:
        settings = AppSettings()
        return JSONResponse({"livekit_url": settings.livekit_url, "scenario": settings.scenario})

    @app.post("/api/token")
    async def create_token(payload: TokenRequest) -> JSONResponse:
        try:
            name = payload.participant_name or f"user-{uuid.uuid4().hex[:8]}"
            jwt_token = _build_token(payload.room_name, name)
            return JSONResponse(
                {
                    "token": jwt_token,
                    "participant_name": name,
                    "room_name": payload.room_name,
                }
            )
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Token generation failed: {exc}") from exc

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("FRONTEND_PORT", "3000"))
    uvicorn.run("webapp.server:app", host="127.0.0.1", port=port, reload=True)

