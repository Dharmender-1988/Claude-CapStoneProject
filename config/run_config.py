"""
RunConfig factory.

Note (openai-agents 0.17.5):
  `hooks` is a parameter of Runner.run(), NOT RunConfig.
  RunConfig carries tracing, model, guardrail overrides, etc.
  PRISMRunHooks is passed directly to Runner.run(hooks=...) in run_with_fallback().
"""

from __future__ import annotations

from agents import RunConfig

from hooks.tool_hooks import PRISMRunHooks

# Single shared hooks instance (stateless rate-limit store is module-level)
prism_hooks = PRISMRunHooks()


def build_run_config(conversation_id: str, user_id: str) -> RunConfig:
    """Build a RunConfig with tracing metadata and safety settings."""
    return RunConfig(
        workflow_name="PRISM Conversational Query",
        group_id=conversation_id,
        trace_metadata={
            "system": "PRISM",
            "version": "1.0.0",
            "user_id": user_id,
            "conversation_id": conversation_id,
        },
        trace_include_sensitive_data=False,
    )
