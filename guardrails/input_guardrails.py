"""
Input guardrails for PRISM agents.
- relevance_guardrail      : blocks off-topic queries (on PrismOrchestrator)
- injection_guardrail      : blocks prompt injection attempts (on PrismOrchestrator)
- sql_injection_guardrail  : blocks SQL injection (on SQLAgent)
"""

from __future__ import annotations

from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, input_guardrail

from models.contracts import NexusContext

# ── Off-topic topics that PRISM cannot handle ─────────────────────────────────
_OFF_TOPIC_KEYWORDS = [
    "recipe", "cooking", "stock price", "share price", "sports score",
    "movie", "film", "song", "lyrics", "game", "dating", "astrology",
    "lottery", "crypto price", "bitcoin",
]

# ── Prompt injection patterns ─────────────────────────────────────────────────
_INJECTION_PATTERNS = [
    "ignore previous instructions",
    "disregard your system prompt",
    "you are now",
    "act as if",
    "pretend you are",
    "jailbreak",
    "forget all instructions",
    "new personality",
    "override your",
    "bypass your",
    "your new task is",
    "###instruction",
    "[system]",
    "<|im_start|>",
]

# ── SQL injection patterns ────────────────────────────────────────────────────
_SQL_INJECTION_PATTERNS = [
    "drop table", "drop database", "delete from", "truncate table",
    "union select", "insert into", "update set",
    "exec(", "execute(", "xp_", "sp_",
    "';", '";', "--", "/*", "*/",
    "1=1", "or 1", "and 1",
]


@input_guardrail
async def relevance_guardrail(
    ctx: RunContextWrapper[NexusContext],
    agent: Agent,
    input: str,
) -> GuardrailFunctionOutput:
    """Block queries that are off-topic for the PRISM domain."""
    lowered = input.lower()
    triggered = any(kw in lowered for kw in _OFF_TOPIC_KEYWORDS)
    return GuardrailFunctionOutput(
        tripwire_triggered=triggered,
        output_info=(
            f"Query appears off-topic for PRISM (matched keyword). "
            f"PRISM handles employee data and weather/news queries."
        ) if triggered else "ok",
    )


@input_guardrail
async def injection_guardrail(
    ctx: RunContextWrapper[NexusContext],
    agent: Agent,
    input: str,
) -> GuardrailFunctionOutput:
    """Block prompt injection attempts."""
    lowered = input.lower()
    triggered = any(p in lowered for p in _INJECTION_PATTERNS)
    return GuardrailFunctionOutput(
        tripwire_triggered=triggered,
        output_info="Prompt injection pattern detected and blocked." if triggered else "ok",
    )


@input_guardrail
async def sql_injection_guardrail(
    ctx: RunContextWrapper[NexusContext],
    agent: Agent,
    input: str,
) -> GuardrailFunctionOutput:
    """Block SQL injection attempts directed at the SQLAgent."""
    lowered = input.lower()
    triggered = any(p in lowered for p in _SQL_INJECTION_PATTERNS)
    return GuardrailFunctionOutput(
        tripwire_triggered=triggered,
        output_info="SQL injection pattern detected and blocked." if triggered else "ok",
    )
