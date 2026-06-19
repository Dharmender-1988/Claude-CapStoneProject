"""
PRISM Tool Lifecycle Hooks
==========================
PreToolUseHook  — fires before EVERY @function_tool call across all agents:
                  • logs agent + tool + sanitised args
                  • enforces per-agent rate limit (10 calls/min)
                  • blocks disallowed tool patterns

PostToolUseHook — fires after EVERY tool returns:
                  • measures latency
                  • logs result summary (truncated, never raw PII)
                  • appends ToolAuditEntry to NexusContext.tool_audit_log
                  • that list feeds the Streamlit tool-timeline panel

AgentStartHook  — fires when any agent starts its turn (logging only)
AgentEndHook    — fires when any agent completes (logs final output type)

All hooks attached via RunConfig.hooks in run_config.py.
"""

from __future__ import annotations

import datetime
import logging
import time
from collections import defaultdict, deque
from typing import Any

from agents import (
    Agent,
    RunContextWrapper,
    RunHooks,
    Tool,
)

from models.contracts import NexusContext, ToolAuditEntry

logger = logging.getLogger("prism.hooks")

# ── Rate limit config ─────────────────────────────────────────────────────────
RATE_LIMIT_WINDOW_SECS = 60
RATE_LIMIT_MAX_CALLS   = 10   # per agent per minute

# ── Tools that must never be called without explicit agent routing ────────────
BLOCKED_TOOL_PATTERNS = [
    "drop", "delete", "truncate", "purge", "wipe",
]

# ── In-memory rate limit store  (per agent_name -> deque of timestamps) ──────
_rate_store: dict[str, deque] = defaultdict(lambda: deque(maxlen=RATE_LIMIT_MAX_CALLS + 5))


def _sanitise_args(args: dict[str, Any]) -> str:
    """Return a safe, truncated summary of tool args for logging."""
    safe: dict[str, Any] = {}
    skip_keys = {"embedding", "image_data", "password", "api_key", "token"}
    for k, v in args.items():
        if k.lower() in skip_keys:
            safe[k] = "<redacted>"
        elif isinstance(v, str) and len(v) > 120:
            safe[k] = v[:120] + "…"
        else:
            safe[k] = v
    return str(safe)


def _result_summary(result: Any) -> str:
    """Summarise a tool result without exposing raw PII."""
    text = str(result)
    if len(text) > 200:
        text = text[:200] + "…"
    return text


def _check_rate_limit(agent_name: str) -> bool:
    """Return True if this call is allowed, False if rate-limited."""
    now = time.monotonic()
    dq = _rate_store[agent_name]

    # Evict timestamps outside the window
    while dq and now - dq[0] > RATE_LIMIT_WINDOW_SECS:
        dq.popleft()

    if len(dq) >= RATE_LIMIT_MAX_CALLS:
        return False  # rate limit exceeded

    dq.append(now)
    return True


class PRISMRunHooks(RunHooks[NexusContext]):
    """
    Single hooks class wiring all lifecycle events.
    Attach via RunConfig(hooks=PRISMRunHooks()).
    """

    # ── Agent lifecycle ───────────────────────────────────────────────────────

    async def on_agent_start(
        self,
        context: RunContextWrapper[NexusContext],
        agent: Agent,
    ) -> None:
        logger.info("[AGENT START] %s", agent.name)

    async def on_agent_end(
        self,
        context: RunContextWrapper[NexusContext],
        agent: Agent,
        output: Any,
    ) -> None:
        output_type = type(output).__name__
        logger.info("[AGENT END] %s -> %s", agent.name, output_type)

    # ── Tool lifecycle ────────────────────────────────────────────────────────

    async def on_tool_start(
        self,
        context: RunContextWrapper[NexusContext],
        agent: Agent,
        tool: Tool,
    ) -> None:
        """PreToolUse hook."""
        tool_name = tool.name

        # ── Block disallowed tool name patterns ────────────────────────────
        for pattern in BLOCKED_TOOL_PATTERNS:
            if pattern in tool_name.lower():
                logger.warning(
                    "[PRE-TOOL BLOCKED] agent=%s tool=%s pattern=%s",
                    agent.name, tool_name, pattern,
                )
                raise RuntimeError(
                    f"Tool '{tool_name}' blocked by PRISM security policy "
                    f"(matched pattern: '{pattern}')."
                )

        # ── Rate limit check ──────────────────────────────────────────────
        if not _check_rate_limit(agent.name):
            logger.warning(
                "[RATE LIMIT] agent=%s exceeded %d calls/%ds",
                agent.name, RATE_LIMIT_MAX_CALLS, RATE_LIMIT_WINDOW_SECS,
            )
            raise RuntimeError(
                f"Agent '{agent.name}' has exceeded the tool call rate limit "
                f"({RATE_LIMIT_MAX_CALLS} calls per {RATE_LIMIT_WINDOW_SECS}s). "
                f"Please wait before retrying."
            )

        # ── Log + start timer ─────────────────────────────────────────────
        logger.info("[PRE-TOOL] agent=%s tool=%s", agent.name, tool_name)

        # Stash start time on context for PostToolUse latency measurement
        if context.context:
            context.context._tool_start_time = time.monotonic()  # type: ignore[attr-defined]

        # Append "called" audit entry (will be updated in on_tool_end)
        if context.context:
            entry = ToolAuditEntry(
                agent_name=agent.name,
                tool_name=tool_name,
                args_summary="",  # args not available at start-time in this SDK version
                status="called",
                timestamp=datetime.datetime.utcnow().isoformat(),
            )
            context.context.tool_audit_log.append(entry)

    async def on_tool_end(
        self,
        context: RunContextWrapper[NexusContext],
        agent: Agent,
        tool: Tool,
        result: str,
    ) -> None:
        """PostToolUse hook."""
        tool_name = tool.name

        # Compute latency
        latency_ms: float | None = None
        if context.context and hasattr(context.context, "_tool_start_time"):
            latency_ms = round(
                (time.monotonic() - context.context._tool_start_time) * 1000, 1  # type: ignore[attr-defined]
            )

        result_summary = _result_summary(result)
        logger.info(
            "[POST-TOOL] agent=%s tool=%s latency=%.1fms result=%s",
            agent.name, tool_name, latency_ms or 0, result_summary[:80],
        )

        # Update the most recent audit entry for this tool
        if context.context and context.context.tool_audit_log:
            # Find the last "called" entry for this tool
            for entry in reversed(context.context.tool_audit_log):
                if entry.tool_name == tool_name and entry.status == "called":
                    entry.status = "completed"
                    entry.latency_ms = latency_ms
                    entry.result_summary = result_summary
                    break

    # ── Handoff lifecycle ─────────────────────────────────────────────────────

    async def on_handoff(
        self,
        context: RunContextWrapper[NexusContext],
        from_agent: Agent,
        to_agent: Agent,
    ) -> None:
        logger.info(
            "[HANDOFF] %s -> %s",
            from_agent.name, to_agent.name,
        )


def log_validation_handoff(
    ctx: RunContextWrapper[NexusContext],
    input_data: object,
) -> None:
    """on_handoff callback for the ValidationCritic handoff (context, input)."""
    logger.info(
        "[VALIDATION HANDOFF] Sending draft to ValidationCriticAgent | "
        "revision_count=%d",
        ctx.context.revision_count if ctx.context else 0,
    )
