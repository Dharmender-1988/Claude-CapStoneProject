"""
WeatherNewsAgent — Tavily live data ingestion into ChromaDB.

Dual identity:
  - As tool ("weather_news_fetcher"): quick inline lookup for the orchestrator
  - Full handoff: complete Tavily -> embed -> upsert pipeline

HITL gate:
  embed_and_upsert has needs_approval=True — a human must approve before any
  data is written to the knowledge base. This surfaces as an interruption in
  RunResult which the Streamlit HITL panel handles.
"""

from __future__ import annotations

from agents import Agent

from config.models import AGENT_SETTINGS, get_claude_model
from models.contracts import WeatherNewsResult
from tools.chroma_tools import embed_and_upsert
from tools.tavily_tools import fetch_news, fetch_weather

_INSTRUCTIONS = """
You are WeatherNewsAgent, the live data specialist for PRISM.

WORKFLOW (follow in order):
1. Call fetch_weather with the location to get current conditions.
2. Call fetch_news with the location to get recent headlines.
3. Call embed_and_upsert for EACH piece of content retrieved  (requires approval).

RULES (non-negotiable):
- NEVER invent, estimate, or extrapolate weather data. Only report what tools return.
- NEVER invent news headlines. Only report what fetch_news returns.
- If fetch_weather or fetch_news return empty, report that honestly.
- Always use canonical location names (e.g. "Bangalore" not "Bengaluru").
- embed_and_upsert requires human approval — do not skip it or work around it.
- Populate WeatherNewsResult with exactly what the tools returned.
""".strip()


def build_weather_news_agent() -> Agent:
    return Agent(
        name="WeatherNewsAgent",
        instructions=_INSTRUCTIONS,
        tools=[
            fetch_weather,
            fetch_news,
            embed_and_upsert,      # needs_approval=True -> HITL interruption
        ],
        output_type=WeatherNewsResult,
        model=get_claude_model(),
        model_settings=AGENT_SETTINGS,
    )


weather_news_agent = build_weather_news_agent()
