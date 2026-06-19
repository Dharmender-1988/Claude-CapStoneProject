"""SQLAlchemySession factory and sync engine helpers."""

from __future__ import annotations

from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session as SyncSession


@lru_cache(maxsize=1)
def get_sync_engine():
    from config.settings import settings
    sync_url = settings.database_url.replace("sqlite+aiosqlite", "sqlite")
    return create_engine(sync_url, echo=False, connect_args={"check_same_thread": False})


def get_db_session() -> SyncSession:
    """Yield a synchronous SQLAlchemy session for tools."""
    return SyncSession(get_sync_engine())


def get_prism_session(session_id: str):
    """
    Return an openai-agents SQLAlchemySession for multi-turn memory.
    Falls back gracefully if the extension is not available.
    """
    try:
        from agents.extensions.sessions.sqlalchemy_session import SQLAlchemySession
        from config.settings import settings
        return SQLAlchemySession(session_id=session_id, db_url=settings.database_url)
    except ImportError:
        return None


def verify_employee_count() -> dict:
    """Return location distribution for post-seed verification."""
    engine = get_sync_engine()
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT office_location, COUNT(*) as cnt "
                "FROM employees GROUP BY office_location ORDER BY cnt DESC"
            )
        ).fetchall()
        total = conn.execute(text("SELECT COUNT(*) FROM employees")).scalar()
    return {"total": total, "by_location": [dict(r._mapping) for r in rows]}
