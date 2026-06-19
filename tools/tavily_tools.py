"""
Tavily live-data tools: fetch_weather and fetch_news.
These are used by WeatherNewsAgent to pull real-time data before embedding.
"""

from __future__ import annotations

from agents import RunContextWrapper, function_tool

from models.contracts import NexusContext
from utils.location import tavily_weather_query


def _get_tavily():
    from config.settings import settings
    from tavily import TavilyClient
    return TavilyClient(api_key=settings.tavily_api_key)


@function_tool
def fetch_weather(
    ctx: RunContextWrapper[NexusContext],
    location: str,
) -> str:
    """
    Fetch current weather conditions for a location using Tavily Search.
    Returns raw text content from search results. NEVER invent data.
    """
    from utils.location import normalise_location

    canonical = normalise_location(location)
    query = tavily_weather_query(canonical)

    tavily = _get_tavily()
    try:
        results = tavily.search(
            query=query,
            search_depth="basic",
            max_results=3,
            time_range="day",
        )
        texts = [r["content"] for r in results.get("results", []) if r.get("content")]
        if not texts:
            return f"No weather data found for {canonical}."

        if ctx.context:
            ctx.context.last_weather_location = canonical

        combined = "\n\n".join(texts)
        return f"[Weather for {canonical}]\n{combined}"
    except Exception as exc:
        return f"Weather fetch failed for {canonical}: {exc}"


@function_tool
def fetch_news(
    ctx: RunContextWrapper[NexusContext],
    location: str,
    topic: str = "general",
) -> str:
    """
    Fetch latest news for a location using Tavily Search with topic='news'.
    Returns raw text content from search results. NEVER invent headlines.
    """
    from utils.location import normalise_location

    canonical = normalise_location(location)
    tavily = _get_tavily()

    try:
        results = tavily.search(
            query=canonical,
            topic="news",
            search_depth="basic",
            max_results=5,
            time_range="week",
        )
        texts = []
        for r in results.get("results", []):
            title = r.get("title", "")
            content = r.get("content", "")
            url = r.get("url", "")
            if content:
                texts.append(f"- {title}\n  {content}\n  Source: {url}")

        if not texts:
            return f"No news found for {canonical}."

        combined = "\n\n".join(texts)
        return f"[News for {canonical}]\n{combined}"
    except Exception as exc:
        return f"News fetch failed for {canonical}: {exc}"
