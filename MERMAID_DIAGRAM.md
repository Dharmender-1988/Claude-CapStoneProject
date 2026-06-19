# PRISM Agent Interaction - Mermaid Diagrams

## Main Orchestration Flow

```mermaid
graph TD
    User["👤 User<br/>Streamlit UI"]
    
    User -->|Question submitted| Orchestrator["🧠 PRISM Orchestrator<br/>(Claude Opus)"]
    
    Orchestrator -->|Input Validation| Guards["🔐 Guardrails<br/>• Injection<br/>• SQL Injection<br/>• PII Detection"]
    
    Guards -->|Safe input| Router{Intent<br/>Classification}
    
    Router -->|Employee Query| SQLAgent["🗄️ SQL Agent<br/>(ORM-only)"]
    Router -->|KB Lookup| RAGAgent["🔍 RAG Agent<br/>(Semantic Search)"]
    Router -->|Live Data| WeatherAgent["🌤️ Weather/News Agent<br/>(Tavily Integration)"]
    Router -->|Validation| CriticAgent["✅ Validation Critic<br/>(Groundedness Check)"]
    
    SQLAgent -->|Tool: get_employees| SQLiteDB["📊 SQLite<br/>500 Employees"]
    RAGAgent -->|Tool: chroma_query| ChromaDB["📚 ChromaDB<br/>Knowledge Base"]
    WeatherAgent -->|Tool: fetch_weather/news| TavilyAPI["🌐 Tavily API"]
    
    SQLiteDB -->|Query Results| SQLAgent
    ChromaDB -->|Semantic Results| RAGAgent
    TavilyAPI -->|Live Data| WeatherAgent
    
    WeatherAgent -->|embed_and_upsert| HITL["✋ HITL Gate<br/>Human Approval"]
    
    HITL -->|Approved| ChromaDB
    HITL -->|Rejected| Logger["📝 Audit Log"]
    
    SQLAgent -->|Result| Aggregator["📦 Response<br/>Aggregation"]
    RAGAgent -->|Result| Aggregator
    WeatherAgent -->|Result| Aggregator
    
    Aggregator -->|Generated Response| CriticAgent
    
    CriticAgent -->|Groundedness Score| Formatter["🎨 Response Format<br/>+ Badge<br/>🟢/🟡/🔴"]
    
    Formatter -->|Final Response<br/>+ Sources| User
    Formatter -->|Audit Event| Logger
    
    Logger -->|Trace Data| SystemTab["📊 System Tab<br/>Audit Dashboard"]
```

---

## Agent Tool Execution & Hooks

```mermaid
graph LR
    subgraph PreHook["🔴 PreToolUseHook"]
        RateLimit["Rate Limit<br/>Check<br/>10 calls/min"]
        AuthCheck["Auth<br/>Verify"]
        ParamSanitize["Param<br/>Sanitization"]
    end
    
    subgraph ToolExecution["⚙️ Tool Execution"]
        RunTool["Execute<br/>Agent Tool"]
        ErrorHandle["Error<br/>Handling"]
    end
    
    subgraph PostHook["🟢 PostToolUseHook"]
        Logging["Log<br/>Duration<br/>Status"]
        Audit["Record<br/>Audit<br/>Trail"]
    end
    
    PreHook -->|Pass| ToolExecution
    PreHook -->|Fail| Reject["❌ Reject<br/>Tool Call"]
    
    ToolExecution -->|Success| PostHook
    ToolExecution -->|Error| PostHook
    
    PostHook -->|Complete| Result["✅ Return<br/>Result"]
    
    Reject -->|Log| SystemTab["📊 Audit Log"]
    PostHook -->|Log| SystemTab
```

---

## RAG Pipeline Detail

```mermaid
graph TD
    UserQuery["👤 User Query<br/>e.g., 'Weather in Delhi?'"]
    
    UserQuery -->|Normalize| LocationNorm["📍 Location<br/>Normalization<br/>delhi → Delhi"]
    
    LocationNorm -->|Create Embedding| EmbedQuery["🧮 Generate Query<br/>Embedding<br/>(EMBEDDING_MODEL)"]
    
    EmbedQuery -->|Cosine Similarity| ChromaSearch["🔍 ChromaDB Search<br/>top_k=5"]
    
    ChromaSearch -->|Retrieve| Chunks["📄 Retrieved Chunks<br/>score: 0.0-1.0"]
    
    Chunks -->|Filter| Threshold["🔀 Relevance<br/>Threshold Check"]
    
    Threshold -->|Pass| RetrievalResult["✅ RetrievalResult<br/>chunks + metadata<br/>+ confidence"]
    Threshold -->|Fail| Fallback["⚠️ Query KB<br/>directly or<br/>ask Orchestrator"]
    
    RetrievalResult -->|Return| Orchestrator["🧠 Orchestrator<br/>Synthesizes<br/>Response"]
    Fallback -->|Return| Orchestrator
```

---

## Groundedness Validation Pipeline

```mermaid
graph TD
    Response["📝 Generated<br/>Response"]
    
    Response -->|Fact Check| ValidationCritic["✅ ValidationCritic<br/>Agent"]
    
    ValidationCritic -->|Analyze| FactCheck["🔍 Fact Checking<br/>• Cross-reference<br/>• Check sources<br/>• Detect hallucination"]
    
    FactCheck -->|Score| Scoring["📊 Scoring Logic<br/>0.0 → 1.0"]
    
    Scoring -->|≥0.85| HighConfidence["🟢 High Confidence<br/>Groundedness: ≥85%"]
    Scoring -->|0.70-0.84| MediumConfidence["🟡 Medium Confidence<br/>Groundedness: 70-84%"]
    Scoring -->|<0.70| LowConfidence["🔴 Low Confidence<br/>Groundedness: <70%"]
    
    HighConfidence -->|Badge| UIDisplay["✨ Display in UI<br/>with green badge"]
    MediumConfidence -->|Badge + Warning| UIDisplay
    LowConfidence -->|Badge + Alert| UIDisplay
    
    UIDisplay -->|Show Sources| SourceExpander["📖 Expandable<br/>Source Chunks<br/>• Location<br/>• Topic<br/>• Relevance<br/>• URL"]
    
    SourceExpander -->|Render| User["👤 User"]
```

---

## Weather/News Ingestion & HITL

```mermaid
graph TD
    Trigger["🌤️ User Trigger:<br/>'Fetch weather<br/>in Bangalore'"]
    
    Trigger -->|Call| WeatherAgent["🌤️ WeatherNewsAgent"]
    
    WeatherAgent -->|Normalize Location| LocationMap["📍 Location Map<br/>bangalore → Bangalore"]
    
    LocationMap -->|Query APIs| Tavily["🌐 Tavily API<br/>• fetch_weather<br/>• fetch_news"]
    
    Tavily -->|Results| Extract["📄 Parse & Extract<br/>• Temperature<br/>• Conditions<br/>• News Items"]
    
    Extract -->|Embed| EmbedResults["🧮 Embed with<br/>EMBEDDING_MODEL<br/>(ChromaDB format)"]
    
    EmbedResults -->|Check Gate| HITLCheck{"⚠️ Needs<br/>Approval?<br/>embed_and_upsert<br/>needs_approval=True"}
    
    HITLCheck -->|Yes| ApprovalPanel["✋ HITL Approval Panel<br/>Streamlit Widget<br/>Shows: chunk preview<br/>Score/Relevance<br/>Source URL"]
    
    ApprovalPanel -->|User Action| Approve{Approve or<br/>Reject?}
    
    Approve -->|✅ Approve| SaveKB["💾 Save to ChromaDB<br/>INSERT chunk<br/>+ metadata"]
    Approve -->|❌ Reject| DiscardLog["📝 Log Rejection<br/>Reason<br/>User ID<br/>Timestamp"]
    
    SaveKB -->|Success| UpdateUI["🔄 Update KB Tab<br/>Refresh chunk list<br/>Show new data"]
    DiscardLog -->|Result| AuditTrail["📊 Audit Trail<br/>System Tab"]
    UpdateUI -->|Notify| User["👤 User<br/>KB Updated"]
```

---

## Fallback & Error Handling

```mermaid
graph TD
    AgentCall["🧠 Agent Call<br/>Claude Opus"]
    
    AgentCall -->|Success| ReturnResult["✅ Return<br/>Result"]
    
    AgentCall -->|Error: Rate Limit| RetryBackoff["⏱️ Exponential<br/>Backoff<br/>attempt 1-3"]
    AgentCall -->|Error: Unavailable| TryFallback["🔄 LiteLLM<br/>Fallback"]
    
    RetryBackoff -->|Retry| AgentCall
    RetryBackoff -->|Max Retries| TryFallback
    
    TryFallback -->|Use GPT-4o| GPTCall["🤖 OpenAI<br/>GPT-4o"]
    
    GPTCall -->|Success| Indicator["📢 Return + Indicator<br/>'Using GPT-4o'<br/>in UI"]
    GPTCall -->|Fail| GracefulFail["❌ Graceful Failure<br/>User-Friendly<br/>Error Message"]
    
    Indicator -->|Return| User["👤 User"]
    GracefulFail -->|Return| User
    ReturnResult -->|Return| User
    
    GracefulFail -->|Log| AuditTrail["📊 System Tab<br/>Error Log"]
```

---

## Session & Rate Limiting

```mermaid
graph TD
    UserSession["👤 Session Start<br/>session_id = UUID"]
    
    UserSession -->|Initialize| SessionContext["📋 SessionContext<br/>• API keys<br/>• Chat history<br/>• Agent call count<br/>• Approval queue<br/>• Config flags"]
    
    SessionContext -->|Per Request| RateLimiter["⏱️ Rate Limiter<br/>Track per-agent calls"]
    
    RateLimiter -->|SQLAgent: N calls| SQLCounter["Counter: SQL<br/>0-10/min"]
    RateLimiter -->|RAGAgent: N calls| RAGCounter["Counter: RAG<br/>0-10/min"]
    RateLimiter -->|WeatherAgent: N calls| WeatherCounter["Counter: Weather<br/>0-10/min"]
    
    SQLCounter -->|Check| LimitCheck{Limit<br/>Exceeded?}
    RAGCounter -->|Check| LimitCheck
    WeatherCounter -->|Check| LimitCheck
    
    LimitCheck -->|No| AllowCall["✅ Allow Call"]
    LimitCheck -->|Yes| DenyCall["❌ Deny Call<br/>Suggest Retry"]
    
    AllowCall -->|Execute| ToolRun["⚙️ Tool Execution"]
    DenyCall -->|Wait| BackoffWait["⏳ Backoff Queue"]
    
    ToolRun -->|Increment| Counters["Update<br/>Counters"]
    BackoffWait -->|Retry| LimitCheck
    
    Counters -->|Persist| AuditLog["📊 Audit Log<br/>System Tab"]
```

---

## Complete Q&A Flow Example

```mermaid
sequenceDiagram
    participant User as 👤 User
    participant Streamlit as 🖥️ Streamlit UI
    participant Orchestrator as 🧠 Orchestrator
    participant Guards as 🔐 Guards
    participant Agents as 🤖 Agents
    participant Tools as ⚙️ Tools
    participant Data as 💾 Data
    participant Critic as ✅ Critic
    
    User ->> Streamlit: Ask: "Employee count in Delhi?<br/>And weather there?"
    
    Streamlit ->> Orchestrator: Submit question
    
    Orchestrator ->> Guards: Validate input
    Guards -->> Orchestrator: ✓ Safe
    
    Orchestrator ->> Agents: Route intent (multitask)
    
    par SQL Path
        Agents ->> Tools: Call get_employees(location=Delhi)
        Tools ->> Data: Query SQLite
        Data -->> Tools: 60 records
        Tools -->> Agents: EmployeeQueryResult
    and RAG Path
        Agents ->> Tools: Call chroma_query("weather Delhi")
        Tools ->> Data: Search ChromaDB
        Data -->> Tools: Top-3 chunks
        Tools -->> Agents: RetrievalResult
    end
    
    Agents -->> Orchestrator: [result1] + [result2]
    
    Orchestrator ->> Orchestrator: Synthesize response
    Orchestrator ->> Critic: "60 employees in Delhi.<br/>Current temp: 32°C"
    
    Critic ->> Critic: Fact check & grade
    Critic -->> Orchestrator: groundedness=0.92
    
    Orchestrator ->> Streamlit: Final response + 🟢 badge
    Streamlit ->> User: Display with sources
```

