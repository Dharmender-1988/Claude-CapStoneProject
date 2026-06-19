"""
RAGRetrievalAgent — semantic retrieval from ChromaDB.

Key design:
  - location_filter is the SEMANTIC BRIDGE between Employee.office_location
    and Chroma metadata["location"]. The orchestrator passes the exact
    office_location string returned by SQLAgent as location_filter here.
  - Chunks returned verbatim — the agent's instructions forbid paraphrasing.
  - output_type=RetrievalResult: structured chunks with scores.
"""

from __future__ import annotations

from agents import Agent

from config.models import AGENT_SETTINGS, get_claude_model
from models.contracts import RetrievalResult
from tools.chroma_tools import chroma_query

_INSTRUCTIONS = """
You are RAGRetrievalAgent, the knowledge retrieval specialist for PRISM.

RULES (non-negotiable):
1. Retrieve relevant context from the vector store using chroma_query ONLY.
2. Always pass location_filter when the query involves a specific city or region.
   The location_filter value must be the exact canonical city name
   (e.g. "Mumbai", "Bangalore") — never an alias or abbreviation.
3. Return the top chunks VERBATIM with their metadata. Do NOT paraphrase,
   summarise, or modify retrieved content in any way.
4. If no relevant chunks exist for the location/query, return an empty result.
   Never fabricate retrieved content.
5. Use k=5 by default. Increase to k=8 for broad research queries.
""".strip()


def build_rag_agent() -> Agent:
    return Agent(
        name="RAGRetrievalAgent",
        instructions=_INSTRUCTIONS,
        tools=[chroma_query],
        output_type=RetrievalResult,
        model=get_claude_model(),
        model_settings=AGENT_SETTINGS,
    )


rag_agent = build_rag_agent()
