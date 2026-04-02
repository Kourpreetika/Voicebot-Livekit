"""Application settings loaded from environment and scenario YAML."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ScenarioName = Literal["sales"]

_ROOT = Path(__file__).resolve().parents[1]


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env.local", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    livekit_url: str = Field(validation_alias="LIVEKIT_URL")
    livekit_api_key: str = Field(validation_alias="LIVEKIT_API_KEY")
    livekit_api_secret: str = Field(validation_alias="LIVEKIT_API_SECRET")

    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", validation_alias="OPENAI_MODEL")

    # Project is intentionally locked to the sales scenario.
    scenario: ScenarioName = Field(default="sales", validation_alias="SCENARIO")
    agent_name: str = Field(default="voicebot-screening", validation_alias="AGENT_NAME")

    elevenlabs_voice_en_in: str = Field(default="", validation_alias="ELEVENLABS_VOICE_EN_IN")
    elevenlabs_voice_hi: str = Field(default="", validation_alias="ELEVENLABS_VOICE_HI")

    third_language_code: str | None = Field(default=None, validation_alias="THIRD_LANGUAGE_CODE")


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@lru_cache
def get_scenario_config(name: ScenarioName) -> dict[str, Any]:
    path = _ROOT / "config" / "scenarios" / f"{name}_config.yaml"
    data = _load_yaml(path)
    data["scenario_name"] = name
    return data


def get_system_prompt_path(name: ScenarioName) -> Path:
    return _ROOT / "config" / "prompts" / f"{name}_system_prompt.txt"


def load_system_prompt(name: ScenarioName) -> str:
    path = get_system_prompt_path(name)
    if not path.exists():
        return "You are a professional voice assistant."
    return path.read_text(encoding="utf-8")


def ensure_api_keys_exported() -> None:
    """Ensure provider SDKs see API keys from pydantic settings / dotenv."""
    settings = AppSettings()
    if settings.openai_api_key:
        os.environ.setdefault("OPENAI_API_KEY", settings.openai_api_key)
