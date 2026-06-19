"""Environment settings loaded via pydantic-settings."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── LLM Keys ─────────────────────────────────────────────────────────────
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")

    # ── External APIs ─────────────────────────────────────────────────────────
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")

    # ── Database ──────────────────────────────────────────────────────────────
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/prism.db",
        alias="DATABASE_URL",
    )

    # ── Chroma ────────────────────────────────────────────────────────────────
    chroma_persist_path: str = Field(
        default="./data/chroma_db",
        alias="CHROMA_PERSIST_PATH",
    )

    # ── App ───────────────────────────────────────────────────────────────────
    prism_env: str = Field(default="development", alias="PRISM_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    prism_groundedness_threshold: float = Field(
        default=0.85, alias="PRISM_GROUNDEDNESS_THRESHOLD"
    )

    @model_validator(mode="after")
    def _propagate_keys(self) -> "Settings":
        """Push keys into os.environ so LiteLLM and OpenAI SDK pick them up."""
        if self.anthropic_api_key:
            os.environ["ANTHROPIC_API_KEY"] = self.anthropic_api_key
        if self.openai_api_key:
            os.environ["OPENAI_API_KEY"] = self.openai_api_key
        if self.tavily_api_key:
            os.environ["TAVILY_API_KEY"] = self.tavily_api_key
        # Ensure data dirs exist
        Path("data").mkdir(exist_ok=True)
        Path(self.chroma_persist_path).mkdir(parents=True, exist_ok=True)
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
