"""Model provider instances used across all agents."""

from __future__ import annotations

import os

from agents import ModelSettings

# ── Primary: Claude via LiteLLM ───────────────────────────────────────────────
# Defer import so missing package gives a clear error at startup, not import time.
def get_claude_model():
    from agents.extensions.models.litellm_model import LitellmModel
    return LitellmModel(model="anthropic/claude-haiku-4-5-20251001")


def get_gpt4o_model():
    from openai import AsyncOpenAI
    from agents import OpenAIChatCompletionsModel
    client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))
    return OpenAIChatCompletionsModel(model="gpt-4o", openai_client=client)


# ── ModelSettings presets ────────────────────────────────────────────────────
ORCHESTRATOR_SETTINGS = ModelSettings(temperature=0.1, max_tokens=2048)
AGENT_SETTINGS        = ModelSettings(temperature=0.0, max_tokens=1024)
CRITIC_SETTINGS       = ModelSettings(temperature=0.0, max_tokens=1024)
