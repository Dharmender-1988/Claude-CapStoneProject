# PRISM Agent Architecture & Flow Diagram

## High-Level System Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           USER INTERACTION                                  │
│                    (Streamlit Web Interface)                                │
│                   • Chat Tab                                                │
│                   • KB Management                                           │
│                   • Employee Search                                         │
│                   • System Diagnostics                                      │
└────────────────────────────┬────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                   PRISM ORCHESTRATOR                                        │
│              (Claude Opus - Primary Router)                                 │
│                                                                             │
│  ┌─ Input Processing ─┐                                                    │
│  │ • Injection Guard  │                                                    │
│  │ • PII Detection    │                                                    │
│  │ • Intent Analysis  │                                                    │
│  └────────────────────┘                                                    │
└────┬─────────┬──────────┬──────────────┬───────────────────┬────────────────┘
     │         │          │              │                   │
     ▼         ▼          ▼              ▼                   ▼
┌─────────┐ ┌──────────┐ ┌────────────┐ ┌──────────────┐ ┌──────────────┐
│ SQL     │ │ RAG      │ │ Weather &  │ │ Validation  │ │ Response     │
│ Agent   │ │ Retrieval│ │ News Agent │ │ Critic      │ │ Formatter    │
│         │ │ Agent    │ │            │ │             │ │              │
└────┬────┘ └────┬─────┘ └──────┬─────┘ └──────┬──────┘ └──────┬───────┘
     │           │              │               │              │
     ▼           ▼              ▼               ▼              │
  ┌─────────────────────────────────────────────────────┐     │
  │        AGENT TOOL EXECUTION LAYER                  │     │
  │                                                    │     │
  │  • PreToolUseHook (rate limit: 10/min)            │     │
  │  • PostToolUseHook (audit trail)                  │     │
  │  • Error Handling & Retry Logic                   │     │
  └─────────────────────────────────────────────────────┘     │
     │           │              │               │              │
     ▼           ▼              ▼               ▼              │
┌─────────┐ ┌──────────┐ ┌────────────┐ ┌──────────────┐     │
│ SQLite  │ │ ChromaDB │ │ Tavily API │ │ LiteLLM      │     │
│ Employee│ │ Knowledge│ │ (Weather & │ │ (Fallback)   │     │
│ Database│ │ Base     │ │  News)     │ │ GPT-4o       │     │
└──────┬──┘ └────┬─────┘ └──────┬─────┘ └──────┬──────┘     │
       │         │              │               │             │
       │         └──────────────┼───────────────┘             │
       │                        │                             │
       └────────────────────────┼─────────────────────────────┘
                                │
                    ┌───────────┴────────────┐
                    │ Groundedness Scoring   │
                    │ (≥85%: 🟢, 70-84%: 🟡,│
                    │  <70%: 🔴)             │
                    └───────────┬────────────┘
                                │
                                ▼
                     ┌──────────────────────┐
                     │ HITL Approval Panel  │
                     │ (If KB write needed) │
                     └──────────┬───────────┘
                                │
                    ┌───────────┴───────────┐
                    │                       │
                    ▼                       ▼
              ┌─────────────┐          ┌─────────────┐
              │ Approve     │          │ Reject      │
              │ → Save to KB│          │ → Discard   │
              └─────────────┘          └─────────────┘
                    │                       │
                    └───────────┬───────────┘
                                │
                                ▼
                     ┌──────────────────────┐
                     │ Response to User +   │
                     │ Source Attribution   │
                     │ & Audit Log          │
                     └──────────────────────┘
```

---

## Detailed Agent Interaction Map

### 1. **SQL Agent Path** (Employee Queries)
```
User Question: "Find all employees in Mumbai"
                        │
                        ▼
        PrismOrchestrator (intent: SQL lookup)
                        │
                        ▼
            SQLAgent (via openai-agents)
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    Input          Tool Selection  SQL Injection
    Guardrail      • get_employees Guard
    (PII check)    • by_location
                   • by_dept
                        │
                        ▼
                   SQLAlchemy ORM
                   (type-safe queries)
                        │
                        ▼
                   SQLite Database
                   (500 employees)
                        │
                        ▼
            EmployeeQueryResult
            (with location distribution)
                        │
                        ▼
            Streamlit Employees Tab
            (render table + chart)
```

### 2. **RAG Agent Path** (Knowledge Base Retrieval)
```
User Question: "What's the weather in Delhi?"
                        │
                        ▼
        PrismOrchestrator (intent: KB lookup)
                        │
                        ▼
        RAGRetrievalAgent
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
    Input Guard  ChromaDB Query  Relevance
    • Injection  • Cosine        Filter
    • PII        similarity      (threshold)
                 • Top-K=5
                        │
                        ▼
               RetrievalResult
               (chunks + scores)
                        │
                        ▼
            Return to Orchestrator
            (with source metadata)
```

### 3. **Weather & News Agent Path** (Live Data Ingestion)
```
User Trigger: "Fetch latest weather in Bangalore"
                        │
                        ▼
        WeatherNewsAgent
                        │
        ┌───────────────┼──────────────┐
        │               │              │
        ▼               ▼              ▼
    Tavily API    Location         Tool Limit
    • fetch_      Normalization    Check (10/min
    weather       (delhi → Delhi)   rate limit)
    • fetch_news
                        │
                        ▼
            Extract & Embed Results
            (using EMBEDDING_MODEL)
                        │
                        ▼
            embed_and_upsert()
            (needs_approval=True)
                        │
                        ▼
        ┌───────────────────────────┐
        │  HITL APPROVAL REQUIRED   │
        └──────────┬────────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
    [Approved]          [Rejected]
        │                     │
        ▼                     ▼
    Save to          Discard
    ChromaDB         + Log Rejection
        │
        ▼
    Update KB Tab Display
    (new chunks visible)
```

### 4. **Validation Critic Path** (Groundedness Scoring)
```
Orchestrator generates response
                │
                ▼
    ValidationCriticAgent
                │
        ┌───────┴───────────────┐
        │                       │
        ▼                       ▼
    Fact Verification    Scoring Logic
    • Check sources      • High: ≥85%
    • Cross-reference    • Medium: 70-84%
    • Detect hallucination• Low: <70%
                        │
                        ▼
                ValidationReport
                (score + reasons)
                        │
        ┌───────────────┴───────────────┐
        │                               │
    Score ≥ 85%?              Score < 85%?
        │                           │
        ▼                           ▼
    🟢 Show green          🟡/🔴 Show warning
    badge                   + suggest revise
        │                           │
        └───────────────┬───────────┘
                        │
                    Return to UI
```

### 5. **GPT-4o Fallback Path** (Failover)
```
Claude Opus Unavailable/Rate Limited
                │
                ▼
    run_with_fallback()
                │
        ┌───────┴────────┐
        │                │
        ▼                ▼
    Retry with   Use LiteLLM
    Claude?      → GPT-4o
    (exponential
    backoff)     Same tools
                 Same response
                 format
                 (indicator in UI)
```

---

## Data Flow Context

### Input Pipeline (Security)
```
User Input
    │
    ├─→ injection_guardrail()      ← Blocks SQL/prompt injection
    │
    ├─→ sql_injection_guardrail()  ← Blocks ORM escaping attempts
    │
    ├─→ pii_leak_guardrail()       ← Prevents bulk employee data dumps
    │
    └─→ Sanitized → PrismOrchestrator
```

### Output Pipeline (Quality)
```
Agent Response
    │
    ├─→ ValidationCriticAgent     ← Groundedness scoring (0.0–1.0)
    │
    ├─→ Source Attribution        ← Chunk metadata + relevance
    │
    ├─→ Format & Badge            ← 🟢/🟡/🔴 groundedness icon
    │
    └─→ Audit Log (PrePostToolUseHook)
       (rate limits, latency, errors)
```

### Audit Trail
```
Every tool call:
┌─────────────────────────────────────┐
│ PreToolUseHook                      │
├─────────────────────────────────────┤
│ • Rate limit check (10/min/agent)  │
│ • Timestamp & agent ID              │
│ • Tool name & params (sanitized)   │
└────────────┬────────────────────────┘
             │
        Tool Execution
             │
┌────────────▼────────────────────────┐
│ PostToolUseHook                     │
├─────────────────────────────────────┤
│ • Duration (ms)                    │
│ • Status (success/error/rate_limit)│
│ • Output size (tokens)              │
│ • Error type (if any)               │
└─────────────────────────────────────┘
             │
        System Tab → Audit Log
```

---

## Agent Capabilities Matrix

| Agent | Primary Role | Tools | Data Source | Output Type | Guardrails |
|-------|--------------|-------|-------------|-------------|-----------|
| **PrismOrchestrator** | Router & Synthesizer | N/A (delegates) | All sources | `str` | Input validators |
| **SQLAgent** | Employee lookup | `get_employees`, `by_location`, `by_dept` | SQLite | `EmployeeQueryResult` | SQL injection, PII |
| **RAGRetrievalAgent** | KB search | `chroma_query` | ChromaDB | `RetrievalResult` | Injection, relevance |
| **WeatherNewsAgent** | Live ingestion | `fetch_weather`, `fetch_news`, `embed_and_upsert` | Tavily API | `WeatherNewsResult` | HITL approval, rate limit |
| **ValidationCriticAgent** | QA & scoring | `validate` | Response text | `ValidationReport` | N/A (final gate) |

---

## Rate Limiting & Resource Control

```
PreToolUseHook Rate Limiter:
┌─────────────────────────────────────┐
│ Per Agent: 10 calls/minute          │
├─────────────────────────────────────┤
│ SQLAgent:          0-10 calls       │
│ RAGRetrievalAgent: 0-10 calls       │
│ WeatherNewsAgent:  0-10 calls       │
│ ValidationCriticAgent: unlimited    │
│ (critic doesn't count)              │
└─────────────────────────────────────┘

If limit exceeded:
  agent_call() → Rate Limit Hit
      │
      ├─→ Log violation
      ├─→ Wait & retry (backoff)
      └─→ Fail gracefully if persistent
```

---

## Error Handling Flow

```
Any Agent Fails
     │
     ├─→ Retry with exponential backoff
     │   (attempt 1-3)
     │
     ├─→ If Claude unavailable:
     │   └─→ Try GPT-4o fallback
     │       (via LiteLLM)
     │
     └─→ If all fail:
         ├─→ Log to audit trail
         ├─→ Return user-friendly error
         └─→ Suggest manual KB refresh
             or employee search
```

---

## Session State Tracking

```
SessionContext (per user session):
┌────────────────────────────────┐
│ session_id (UUID)              │
│ api_keys (Anthropic, OpenAI)   │
│ chat_history                   │
│ last_groundedness_score        │
│ kb_approval_queue              │
│ agent_call_count (for limits)  │
│ validation_critic_enabled      │
│ fallback_model (Claude/GPT)    │
└────────────────────────────────┘
```

