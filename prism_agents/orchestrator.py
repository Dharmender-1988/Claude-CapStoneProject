"""
PrismOrchestrator — the top-level conversational brain of PRISM.

Architecture:
  - Sub-agents exposed as tools via .as_tool() for inline results
  - ValidationCriticAgent via full handoff() for every response
  - Dynamic instructions callable reading NexusContext
  - Input guardrails: relevance + injection
  - Output guardrails: pii_leak
  - GPT-4o fallback via run_with_fallback() when Claude Haiku fails
"""

from __future__ import annotations

import logging

from agents import Agent, ModelSettings, Runner, RunContextWrapper, handoff

from models.contracts import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
)

from agents.extensions.models.litellm_model import LitellmModel

from config.models import (
    ORCHESTRATOR_SETTINGS,
    get_claude_model,
    get_gpt4o_model,
)
from config.run_config import build_run_config, prism_hooks
from guardrails.input_guardrails import injection_guardrail, relevance_guardrail
from guardrails.output_guardrails import pii_leak_guardrail
from hooks.tool_hooks import log_validation_handoff
from models.contracts import DraftResponsePayload, NexusContext
from prism_agents.validation_critic import validation_critic_agent
from prism_agents.sql_agent import sql_agent
from prism_agents.rag_agent import rag_agent
from prism_agents.weather_news_agent import weather_news_agent

logger = logging.getLogger("prism.orchestrator")


# ── Orchestrator instructions ───────────────────────────────────────────────────

_ORCHESTRATOR_INSTRUCTIONS = """
You are PrismOrchestrator, the conversational brain of PRISM —
the Persistent Retrieval & Intelligence Synthesis Machine.

You answer questions about:
  1. Employees (name, department, location, age) via employee_lookup
  2. Real-time weather and news via weather_news_fetcher
  3. Stored weather/news knowledge via knowledge_retriever

WORKFLOW:
  - For employee + weather queries: call employee_lookup FIRST to get
    office_location, then call knowledge_retriever with that exact location.
  - For live data requests: call weather_news_fetcher.
  - For knowledge base queries: call knowledge_retriever.
  - ALWAYS call validate_and_ground_response with your draft before
    returning the final answer to the user.

ZERO-HALLUCINATION CONTRACT:
  - NEVER fabricate employee names, IDs, departments, or locations.
  - NEVER invent weather conditions or news headlines.
  - ONLY state facts that tools have returned in this conversation.
  - If tools return no data, say so clearly.
""".strip()


# ── Orchestrator ──────────────────────────────────────────────────────────────

def build_orchestrator() -> Agent:
    return Agent(
        name="PrismOrchestrator",
        instructions=_ORCHESTRATOR_INSTRUCTIONS,
        tools=[
            sql_agent.as_tool(
                tool_name="employee_lookup",
                tool_description=(
                    "Query the employee database by name, department, location, "
                    "age, or employee ID. Returns structured employee records "
                    "including the exact office_location field. Use this before "
                    "calling knowledge_retriever for location-specific queries."
                ),
            ),
            rag_agent.as_tool(
                tool_name="knowledge_retriever",
                tool_description=(
                    "Retrieve semantically relevant weather and news chunks from "
                    "the vector store. Pass location_filter as the exact "
                    "office_location returned by employee_lookup to scope results "
                    "to a specific city. Returns chunks with relevance scores."
                ),
            ),
            weather_news_agent.as_tool(
                tool_name="weather_news_fetcher",
                tool_description=(
                    "Fetch live weather conditions and recent news for a given "
                    "location using Tavily. Embeds the results into the vector "
                    "store for future retrieval (requires approval). Use this "
                    "when the user explicitly requests current/live information."
                ),
            ),
        ],
        handoffs=[
            handoff(
                agent=validation_critic_agent,
                tool_name_override="validate_and_ground_response",
                tool_description_override=(
                    "Send a draft response along with the source chunks and "
                    "employee records used to generate it to the groundedness "
                    "critic. Returns an approved ValidationReport or a revision "
                    "with flagged unsupported claims. MUST be called before "
                    "every final response."
                ),
                input_type=DraftResponsePayload,
                on_handoff=log_validation_handoff,
            ),
        ],
        input_guardrails=[relevance_guardrail, injection_guardrail],
        output_guardrails=[pii_leak_guardrail],
        model=get_claude_model(),
        model_settings=ORCHESTRATOR_SETTINGS,
    )


prism_orchestrator = build_orchestrator()


# ── Fallback wrapper ──────────────────────────────────────────────────────────

async def run_with_fallback(
    user_input: str,
    context: NexusContext,
    conversation_id: str,
    session=None,
) -> tuple:
    """
    Run PrismOrchestrator with Claude primary.
    On ModelError (provider failure), clone agent with GPT-4o and retry once.
    Returns (RunResult, used_fallback: bool).
    """
    from agents import Runner
    try:
        from agents.exceptions import ModelError
    except ImportError:
        ModelError = Exception  # type: ignore[misc,assignment]

    run_cfg = build_run_config(
        conversation_id=conversation_id,
        user_id=context.user_id,
    )

    kwargs: dict = dict(
        input=user_input,
        context=context,
        run_config=run_cfg,
        hooks=prism_hooks,    # hooks on Runner.run(), not RunConfig
    )
    if session is not None:
        kwargs["session"] = session

    try:
        result = await Runner.run(prism_orchestrator, **kwargs)
        return result, False

    except (InputGuardrailTripwireTriggered, OutputGuardrailTripwireTriggered):
        raise  # re-raise — handled by caller

    except Exception as exc:
        msg = str(exc).lower()
        is_model_error = any(
            kw in msg for kw in ("anthropic", "litellm", "model", "rate limit", "overloaded")
        )
        if not is_model_error:
            raise

        logger.warning("Claude provider error — switching to GPT-4o fallback: %s", exc)
        fallback_agent = prism_orchestrator.clone(model=get_gpt4o_model())
        kwargs_fb = dict(
            input=user_input,
            context=context,
            run_config=run_cfg,
            hooks=prism_hooks,
        )
        if session is not None:
            kwargs_fb["session"] = session

        result = await Runner.run(fallback_agent, **kwargs_fb)
        return result, True
