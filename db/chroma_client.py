"""ChromaDB persistent client and collection factory."""

from __future__ import annotations

from functools import lru_cache

import chromadb
from chromadb.config import Settings

from constants import CHROMA_COLLECTION


@lru_cache(maxsize=1)
def get_chroma_client() -> chromadb.PersistentClient:
    from config.settings import settings
    return chromadb.PersistentClient(
        path=settings.chroma_persist_path,
        settings=Settings(anonymized_telemetry=False),
    )


@lru_cache(maxsize=1)
def get_weather_news_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        metadata={
            "hnsw:space": "cosine",
            "hnsw:construction_ef": 200,
            "hnsw:search_ef": 100,
        },
    )


def reset_collection() -> None:
    """Drop and recreate the collection (dev/testing only)."""
    client = get_chroma_client()
    try:
        client.delete_collection(CHROMA_COLLECTION)
    except Exception:
        pass
    get_weather_news_collection.cache_clear()
    get_weather_news_collection()


def collection_count() -> int:
    return get_weather_news_collection().count()
