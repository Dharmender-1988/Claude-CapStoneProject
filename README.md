# PRISM — Persistent Retrieval & Intelligence Synthesis Machine

> Multi-agent RAG system · Claude Haiku primary / GPT-4o fallback · ChromaDB · SQLAlchemy · Streamlit

---

## Architecture

```
User → Streamlit UI
         └── PrismOrchestrator (Claude Haiku)
               ├── employee_lookup      → SQLAgent        → SQLite (500 employees)
               ├── knowledge_retriever  → RAGRetrievalAgent → ChromaDB (cosine)
               ├── weather_news_fetcher → WeatherNewsAgent  → Tavily API → ChromaDB
               └── validate_and_ground  → ValidationCriticAgent (groundedness ≥ 0.85)
```

**Anti-hallucination stack:** ORM-only SQL · verbatim chunk retrieval ·
groundedness scoring every response · HITL gate on all KB writes · 3 input
guardrails · 1 output guardrail · hooks audit trail.

---

## Quick Start

### 1. Prerequisites

- Python 3.11+
- The `.venv` at the project root (already created)

### 2. Install dependencies

```bash
cd C:\prism
C:\rag-conversational-engine\.venv\Scripts\uv.exe pip install -r requirements.txt
```

Or if you cloned fresh:

```bash
pip install uv
uv pip install "openai-agents[litellm]" litellm "openai>=1.30.0" \
  "tavily-python>=0.5.0" "sqlalchemy>=2.0.0" "aiosqlite>=0.19.0" \
  "pydantic-settings>=2.0.0" "faker>=24.0.0" "python-dotenv>=1.0.0" \
  "tiktoken>=0.6.0" "chromadb>=0.5.0" "streamlit>=1.35.0"
```

### 3. Configure API keys

```bash
copy .env.example .env
```

Edit `.env`:

```env
ANTHROPIC_API_KEY=sk-ant-...    # required
OPENAI_API_KEY=sk-...           # required for GPT-4o fallback
TAVILY_API_KEY=tvly-...         # required for live weather/news
```

Or set keys in the Streamlit sidebar at runtime.

### 4. Seed the database

```bash
C:\rag-conversational-engine\.venv\Scripts\python.exe scripts\seed_employees.py
```

Expected output:
```
[PRISM] Seeding employee database...
[OK] Seeded 500 employee records
Mumbai          75
Bangalore       75
Delhi           60
...
```

### 5. Run verification

```bash
C:\rag-conversational-engine\.venv\Scripts\python.exe scripts\verify_system.py
```

All checks should pass. With API keys set:

```bash
C:\rag-conversational-engine\.venv\Scripts\python.exe scripts\verify_system.py --llm
```

### 6. Launch the app

```bash
cd C:\prism
C:\rag-conversational-engine\.venv\Scripts\streamlit.exe run app.py
```

Open: **http://localhost:8501**

---

## Features

### Chat Tab
- Conversational Q&A about employees and live weather/news
- Groundedness badge per response: 🟢 ≥85% · 🟡 70-84% · 🔴 <70%
- Source chunk expander with location, topic, relevance, URL
- GPT-4o fallback indicator when Claude is unavailable
- Revision escalation warning after 2 failed groundedness checks

### HITL Approval Panel
Appears when `WeatherNewsAgent` tries to write to the knowledge base.
You must **Approve** or **Reject** before data is persisted.

### Knowledge Base Tab
- Browse stored weather/news chunks by location and topic
- Trigger live Tavily ingestion directly from the UI

### Employees Tab
- Search by name, department, location, age range
- Full results table + location distribution chart

### System Tab
- Full configuration display
- Session trace metadata
- Tool audit log (all hook events)
- Guardrail event history

---

## Agent Roster

| Agent | Role | Output Type |
|---|---|---|
| `PrismOrchestrator` | Top-level brain, routes to specialists | string |
| `SQLAgent` | ORM-only employee queries | `EmployeeQueryResult` |
| `RAGRetrievalAgent` | Semantic chunk retrieval | `RetrievalResult` |
| `WeatherNewsAgent` | Tavily live ingest + embed | `WeatherNewsResult` |
| `ValidationCriticAgent` | Groundedness scoring 0.0–1.0 | `ValidationReport` |

---

## Security

- All API keys from `.env` (never hardcoded)
- `injection_guardrail` on every user input
- `sql_injection_guardrail` on SQLAgent
- `pii_leak_guardrail` blocks bulk employee ID / phone dumps
- `embed_and_upsert` requires human approval (`needs_approval=True`)
- `trace_include_sensitive_data=False` in all RunConfig instances
- PreToolUseHook rate-limits each agent to 10 tool calls/minute

---

## Project Structure

```
C:\prism\
├── app.py                      Streamlit entry point
├── constants.py                EMBEDDING_MODEL (locked), thresholds
├── .env.example                API key template
├── pyproject.toml
├── prism_agents/
│   ├── orchestrator.py         PrismOrchestrator + run_with_fallback
│   ├── sql_agent.py            SQLAgent
│   ├── rag_agent.py            RAGRetrievalAgent
│   ├── weather_news_agent.py   WeatherNewsAgent
│   └── validation_critic.py    ValidationCriticAgent
├── tools/
│   ├── sql_tools.py            ORM-only employee tools
│   ├── chroma_tools.py         chroma_query + embed_and_upsert (HITL)
│   └── tavily_tools.py         fetch_weather + fetch_news
├── guardrails/
│   ├── input_guardrails.py     relevance + injection + sql_injection
│   └── output_guardrails.py    pii_leak
├── hooks/
│   └── tool_hooks.py           PRISMRunHooks (Pre/PostToolUse + rate limit)
├── config/
│   ├── settings.py             pydantic-settings env loader
│   ├── models.py               LitellmModel + GPT-4o fallback instances
│   └── run_config.py           RunConfig factory with hooks
├── models/
│   ├── contracts.py            All Pydantic models + NexusContext
│   └── employee.py             SQLAlchemy ORM
├── utils/
│   ├── location.py             normalise_location() + Tavily query map
│   └── async_runner.py         Async-to-sync bridge for Streamlit
├── db/
│   ├── chroma_client.py        ChromaDB PersistentClient
│   └── session.py              SQLAlchemy session factory
├── scripts/
│   ├── seed_employees.py       500-row seeder (assert + GROUP BY verify)
│   └── verify_system.py        §18 hardening checklist + integration checks
└── data/
    ├── prism.db                SQLite employee database
    └── chroma_db/              ChromaDB persistent storage
```

---

## Phase 2: MCP Extension (future)

Zero changes to Phase 1. Add `mcp_server.py` and one line to `orchestrator.py`:

```python
from agents.mcp import MCPServerStdio
prism_mcp_server = MCPServerStdio(
    name="PRISMDataServer",
    params={"command": "python", "args": ["mcp_server.py"]},
)
# Add mcp_servers=[prism_mcp_server] to prism_orchestrator
```

This exposes PRISM's knowledge base to Claude Desktop and any MCP-compatible host.

---

*PRISM v1.0 · openai-agents 0.17.5 · litellm · Claude Haiku / GPT-4o fallback*
