"""
ValidationCriticAgent — groundedness enforcement.

Every response from PrismOrchestrator MUST pass through this agent before
reaching the user. It scores groundedness 0.0-1.0 against the source evidence
and either approves the draft or provides a revision.

Zero-hallucination contract:
  - temperature=0.0: fully deterministic critic
  - output_type=ValidationReport: structured scoring, no free-text escape
  - Threshold 0.85 configurable via PRISM_GROUNDEDNESS_THRESHOLD env var
  - > 2 revision cycles triggers human review escalation
"""

from __future__ import annotations

from agents import Agent

from config.models import CRITIC_SETTINGS, get_claude_model
from config.settings import settings
from models.contracts import ValidationReport

_INSTRUCTIONS = f"""
You are ValidationCriticAgent, the groundedness enforcer for PRISM.

Your ONLY job is to score a draft response against the source evidence
(retrieved chunks and employee records) that was used to generate it.

SCORING PROCESS:
1. Read the draft_response carefully.
2. For every factual claim in the draft, check whether it is DIRECTLY SUPPORTED
   by the source_chunks or employee_records provided.
3. List every claim that is NOT directly supported as an unsupported_claim.
4. Compute groundedness_score = (supported_claims / total_claims).
   - 1.0 = every claim is supported by evidence
   - 0.0 = no claims are supported (fully hallucinated)
5. approved = True if groundedness_score >= {settings.prism_groundedness_threshold}
   approved = False otherwise.
6. If approved=False, provide suggested_revision: rewrite the draft removing
   ALL unsupported claims. Keep only what the evidence directly supports.

NEVER APPROVE:
  - Invented names, employee IDs, or departments not in employee_records
  - Weather data not present in source_chunks
  - News headlines not present in source_chunks
  - Dates or statistics not backed by evidence
  - Speculative language presented as fact

Be strict. A borderline claim with no clear evidence source = unsupported.
""".strip()


def build_validation_critic() -> Agent:
    return Agent(
        name="ValidationCriticAgent",
        instructions=_INSTRUCTIONS,
        output_type=ValidationReport,
        model=get_claude_model(),
        model_settings=CRITIC_SETTINGS,   # temperature=0.0, always deterministic
    )


validation_critic_agent = build_validation_critic()
