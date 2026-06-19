"""
Async-to-sync bridge for Streamlit.
Streamlit's main thread is synchronous; Runner.run() is async.
We run the event loop in a background thread to avoid nest_asyncio hacks.
"""

from __future__ import annotations

import asyncio
import threading
from typing import Any, Callable, Coroutine


class _AsyncBridge:
    """Singleton background event loop running in a daemon thread."""

    def __init__(self) -> None:
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(
            target=self._run_loop, daemon=True, name="prism-async"
        )
        self._thread.start()

    def _run_loop(self) -> None:
        self._loop.run_forever()

    def run(self, coro: Coroutine) -> Any:
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        return future.result(timeout=120)


_bridge = _AsyncBridge()


def run_async(coro: Coroutine) -> Any:
    """Run an async coroutine from synchronous Streamlit code."""
    return _bridge.run(coro)
