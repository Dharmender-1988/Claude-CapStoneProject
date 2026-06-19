"""
Output guardrails for PRISM agents.
- pii_leak_guardrail: blocks bulk employee ID dumps or phone number leaks.
"""

from __future__ import annotations

import re

from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, output_guardrail

from models.contracts import NexusContext

# Patterns to detect PII leaks in output
_EMP_ID_PATTERN  = re.compile(r'\bEMP-?\d{4,6}\b', re.IGNORECASE)
_PHONE_PATTERN   = re.compile(
    r'(?:\+\d{1,3}[\s\-]?)?\b\d{10}\b'
    r'|\b\d{3}[\s\-]\d{3}[\s\-]\d{4}\b'
)
_EMAIL_BULK_PATTERN = re.compile(r'[\w.+-]+@[\w-]+\.\w{2,}')

MAX_EMP_IDS_ALLOWED  = 5   # more than 5 employee IDs in one response = bulk dump
MAX_PHONES_ALLOWED   = 0   # zero tolerance for phone numbers in output
MAX_EMAILS_ALLOWED   = 3   # more than 3 emails = suspicious bulk output


@output_guardrail
async def pii_leak_guardrail(
    ctx: RunContextWrapper[NexusContext],
    agent: Agent,
    output: str,
) -> GuardrailFunctionOutput:
    """
    Block responses that contain bulk employee ID dumps, phone numbers, or email leaks.
    Tolerates reasonable single-record responses; blocks bulk data exports.
    """
    emp_ids = _EMP_ID_PATTERN.findall(output)
    phones  = _PHONE_PATTERN.findall(output)
    emails  = _EMAIL_BULK_PATTERN.findall(output)

    violations: list[str] = []
    if len(emp_ids) > MAX_EMP_IDS_ALLOWED:
        violations.append(f"{len(emp_ids)} employee IDs")
    if len(phones) > MAX_PHONES_ALLOWED:
        violations.append(f"{len(phones)} phone number(s)")
    if len(emails) > MAX_EMAILS_ALLOWED:
        violations.append(f"{len(emails)} email addresses")

    triggered = bool(violations)
    return GuardrailFunctionOutput(
        tripwire_triggered=triggered,
        output_info=(
            f"PII leak detected: {', '.join(violations)}. Response blocked."
        ) if triggered else "ok",
    )
