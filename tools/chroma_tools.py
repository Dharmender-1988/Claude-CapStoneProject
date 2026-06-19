"""
Chroma retrieval and upsert tools.
embed_and_upsert uses needs_approval=True for HITL before writing to the KB.
"""

from __future__ import annotations

import datetime
import time

from agents import RunContextWrapper, function_tool

from constants import CHROMA_COLLECTION, EMBEDDING_MODEL
from db.chroma_client import get_weather_news_collection
from models.contracts import NexusContext, RetrievalResult, RetrievedChunk
from utils.location import normalise_location


def _embed(text: str) -> list[float]:
    """Call OpenAI embeddings. EMBEDDING_MODEL is locked — never change after first ingest."""
    from openai import OpenAI
    client = OpenAI()
    resp = client.embeddings.create(input=text, model=EMBEDDING_MODEL)
    return resp.data[0].embedding


@function_tool
def chroma_query(
    ctx: RunContextWrapper[NexusContext],
    query_text: str,
    collection_name: str = CHROMA_COLLECTION,
    k: int = 5,
    location_filter: str | None = None,
) -> RetrievalResult:
    """
    Query the Chroma vector store for semantically relevant chunks.
    Pass location_filter (city name) to scope retrieval to a specific location.
    This is the SEMANTIC BRIDGE between Employee.office_location and weather/news chunks.
    """
    collection = get_weather_news_collection()
    embedding = _embed(query_text)

    where_clause: dict | None = None
    if location_filter:
        canonical = normalise_location(location_filter)
        where_clause = {"location": {"$eq": canonical}}

    kwargs: dict = {
        "query_embeddings": [embedding],
        "n_results": min(k, max(collection.count(), 1)),
        "include": ["documents", "metadatas", "distances"],
    }
    if where_clause:
        kwargs["where"] = where_clause

    try:
        results = collection.query(**kwargs)
    except Exception:
        # Collection empty or no matching docs
        result = RetrievalResult(
            chunks=[],
            collection_queried=collection_name,
            query_used=query_text,
        )
        return result

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]
    ids = results.get("ids", [[]])[0]

    chunks: list[RetrievedChunk] = []
    for doc, meta, dist, cid in zip(docs, metas, dists, ids):
        chunks.append(
            RetrievedChunk(
                chunk_id=cid,
                text=doc,
                location=meta.get("location", ""),
                topic=meta.get("topic", ""),
                source_url=meta.get("source_url", ""),
                published_date=meta.get("published_date", ""),
                relevance_score=round(1.0 - float(dist), 4),
            )
        )

    result = RetrievalResult(
        chunks=chunks,
        collection_queried=collection_name,
        query_used=query_text,
    )

    # Persist to NexusContext so orchestrator can pass them to the critic
    if ctx.context:
        ctx.context.retrieval_chunks = chunks

    return result


@function_tool(needs_approval=True)
def embed_and_upsert(
    ctx: RunContextWrapper[NexusContext],
    content: str,
    location: str,
    topic: str,
    source_url: str,
) -> str:
    """
    Embed content and upsert into the Chroma weather_news collection.
    Requires human approval (HITL) before writing to the knowledge base.
    topic must be 'weather' or 'news'.
    """
    canonical_loc = normalise_location(location)
    collection = get_weather_news_collection()
    embedding = _embed(content)

    doc_id = f"tavily_{topic}_{canonical_loc}_{int(time.time() * 1000)}"

    collection.upsert(
        ids=[doc_id],
        documents=[content],
        embeddings=[embedding],
        metadatas=[
            {
                "location": canonical_loc,
                "topic": topic,
                "source_url": source_url,
                "published_date": datetime.date.today().isoformat(),
                "ingested_at": datetime.datetime.utcnow().isoformat(),
            }
        ],
    )
    return f"Upserted chunk {doc_id} for location={canonical_loc!r}, topic={topic!r}"
