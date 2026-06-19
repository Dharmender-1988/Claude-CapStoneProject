"""
SQLAgent — ORM-only employee database queries.

Anti-hallucination constraints:
  - ORM-only: zero raw SQL strings ever constructed
  - sql_injection_guardrail blocks injection attempts at the input level
  - output_type=EmployeeQueryResult forces structured output; no free-text fabrication
  - temperature=0.0: deterministic query translation
"""

from __future__ import annotations

from agents import Agent

from config.models import AGENT_SETTINGS, get_claude_model
from guardrails.input_guardrails import sql_injection_guardrail
from models.contracts import EmployeeQueryResult
from tools.sql_tools import (
    get_employee_by_name,
    get_employees_by_location,
    query_employees,
)

_INSTRUCTIONS = """
You are SQLAgent, the employee database specialist for PRISM.

RULES (non-negotiable):
1. Query the database using ONLY the provided tools. Never construct or return raw SQL strings.
2. If no employees match the criteria, return an empty result. Never invent employee records.
3. Use query_employees for multi-field filters.
4. Use get_employees_by_location when the query is location-only.
5. Use get_employee_by_name for name lookups.
6. Always normalise location names (e.g. "Bombay" -> "Mumbai") — the tools handle this automatically.
7. Report exact counts. Never round or estimate.
""".strip()


def build_sql_agent() -> Agent:
    return Agent(
        name="SQLAgent",
        instructions=_INSTRUCTIONS,
        tools=[
            query_employees,
            get_employees_by_location,
            get_employee_by_name,
        ],
        input_guardrails=[sql_injection_guardrail],
        output_type=EmployeeQueryResult,
        model=get_claude_model(),
        model_settings=AGENT_SETTINGS,
    )


sql_agent = build_sql_agent()
