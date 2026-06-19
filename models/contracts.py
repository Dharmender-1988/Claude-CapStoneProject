"""All Pydantic data contracts and the NexusContext dataclass."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from pydantic import BaseModel, Field


# ── Exception classes ─────────────────────────────────────────────────────────

class InputGuardrailTripwireTriggered(Exception):
    """Raised when an input guardrail blocks a query."""
    def __init__(self, guardrail_result=None):
        self.guardrail_result = guardrail_result
        super().__init__(f"Input guardrail triggered: {guardrail_result}")


class OutputGuardrailTripwireTriggered(Exception):
    """Raised when an output guardrail blocks a response."""
    def __init__(self, guardrail_result=None):
        self.guardrail_result = guardrail_result
        super().__init__(f"Output guardrail triggered: {guardrail_result}")


# ── Tool Output Models ────────────────────────────────────────────────────────

class WeatherNewsResult(BaseModel):
    location: str
    weather_summary: str
    news_headlines: list[str]
    source_urls: list[str]
    ingested_chunk_ids: list[str]


class EmployeeRecord(BaseModel):
    employee_id: int
    name: str
    age: int
    department: str
    office_location: str


class EmployeeQueryResult(BaseModel):
    employees: list[EmployeeRecord]
    total_found: int
    query_description: str


class EmployeeFilter(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    office_location: Optional[str] = None
    age_min: Optional[int] = None
    age_max: Optional[int] = None
    employee_id: Optional[int] = None


class RetrievedChunk(BaseModel):
    chunk_id: str
    text: str
    location: str
    topic: str
    source_url: str
    published_date: str
    relevance_score: float


class RetrievalResult(BaseModel):
    chunks: list[RetrievedChunk]
    collection_queried: str
    query_used: str


# ── Handoff Payload ───────────────────────────────────────────────────────────

class DraftResponsePayload(BaseModel):
    draft_response: str
    source_chunks: list[RetrievedChunk]
    employee_records: list[EmployeeRecord]
    user_query: str


# ── Validation Output ─────────────────────────────────────────────────────────

class ValidationReport(BaseModel):
    approved: bool
    groundedness_score: float = Field(ge=0.0, le=1.0)
    unsupported_claims: list[str]
    suggested_revision: Optional[str] = None
    critic_reasoning: str


# ── Hook Audit Models ─────────────────────────────────────────────────────────

class ToolAuditEntry(BaseModel):
    agent_name: str
    tool_name: str
    args_summary: str
    status: str  # "called" | "completed" | "blocked" | "error"
    latency_ms: Optional[float] = None
    result_summary: Optional[str] = None
    timestamp: str = ""


# ── Run-Context (mutable, not persisted) ─────────────────────────────────────

@dataclass
class NexusContext:
    user_id: str
    conversation_id: str
    last_employee_result: Optional[EmployeeQueryResult] = None
    last_weather_location: Optional[str] = None
    retrieval_chunks: list[RetrievedChunk] = field(default_factory=list)
    validation_history: list[ValidationReport] = field(default_factory=list)
    revision_count: int = 0
    tool_audit_log: list[ToolAuditEntry] = field(default_factory=list)

    def reset_turn(self) -> None:
        """Clear per-turn state before a new user message."""
        self.retrieval_chunks = []
        self.revision_count = 0
        self.tool_audit_log = []
