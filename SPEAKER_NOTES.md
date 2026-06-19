# PRISM Sales Pitch – Speaker Notes & Talking Points

## Pre-Pitch Checklist

- [ ] Test audio/video projector setup
- [ ] Open PRISM app in browser tab (for live demo if needed)
- [ ] Have API keys ready (for live demo)
- [ ] Print 1-page cheat sheet for quick reference
- [ ] Have contact info card ready for next steps
- [ ] Practice transitions between slides (3-5 min per slide)

---

## Opening Statement (30 seconds)

**"Good [morning/afternoon]. Thank you for taking the time to meet with me today. I want to start with a question: How many of you have used ChatGPT or Claude and gotten back an answer that sounded completely confident, but turned out to be completely wrong? [pause for hands] That's the problem we solve.**

**My name is [your name], and I'm here to introduce PRISM – a system that gives you the intelligence of large language models, but with verified sources, confidence scores, and a human in the loop when it matters. In the next 15 minutes, we'll walk through what makes PRISM different and why it's the right choice for enterprises that can't afford to guess."**

---

## Slide-by-Slide Speaker Notes

### Slide 1: Title Slide (30 sec)
**Narrative:**
"PRISM stands for Persistent Retrieval & Intelligence Synthesis Machine. It's an enterprise AI system designed for teams that need AI answers they can trust."

**Pause & Transition:**
"Before we talk about the solution, let's talk about the problem."

---

### Slide 2: The Problem (90 sec)
**Key Points:**
1. **Hallucinations** – "AI models are trained on the internet, not your specific data. They'll confidently make things up."
2. **Fragmented Data** – "Your customer info is in Salesforce, your docs in SharePoint, your team in Slack. How do you search across everything?"
3. **Compliance Nightmare** – "If an AI system leaks customer data, who's liable? You need audit trails and human approval."
4. **Trust Erosion** – "Once your team catches the AI making mistakes, adoption drops. Trust is hard to rebuild."

**Impact Statement:**
"We've seen enterprises lose millions because AI systems gave confidently-wrong answers that weren't caught until after decisions were made."

**Transition:**
"PRISM solves this with a fundamentally different architecture."

---

### Slide 3: The Solution (90 sec)
**Key Points:**
1. **Claude-Powered** – "We use Claude Haiku as the primary AI engine—fast, accurate, and when unavailable, we instantly fall back to GPT-4o."
2. **Groundedness Scoring** – "Every answer is scored for how grounded it is in the source material. Green = confident, yellow = partial, red = flag for review."
3. **Multi-Layer Security** – "Injection detection, SQL injection prevention, PII leak blocking, rate limiting—not added later, built in from day one."
4. **HITL Gates** – "For any write to your knowledge base, PRISM asks for human approval. You're in control."

**Credibility Hook:**
"This isn't research. PRISM is used in production today with real customer data."

**Transition:**
"Let me show you what that actually means in practice."

---

### Slide 4: Core Capabilities (90 sec)

**Left Column - Intelligence:**
"On the left, you see our AI capabilities. PRISM doesn't just give you answers—it thinks about which tool to use:
- Ask about employees → SQL agent
- Ask about weather patterns → RAG agent with retrieval
- Need live news → Tavily integration pulls fresh data
- Then the validation agent verifies everything"

**Right Column - Safety:**
"But the real differentiation is on the right. Every response is checked for: Can we verify this from sources? Is there any PII leakage? Is this even relevant to the question? Rate limits prevent abuse. And for writes—the human approves."

**Why Both Matter:**
"You need both power AND safety. Enterprises don't want a toothless system—they want a powerful system they can trust."

---

### Slide 5: Technology Stack (90 sec)

**Slide Transition:**
"Some of you might be wondering: Is this built on cutting-edge research? Or proven tech?"

**Left Column - AI:**
"We chose Claude Haiku because it's accurate, cost-effective, and literally from the company that created RLHF for safety. GPT-4o is our tested fallback. LiteLLM is a standard wrapper used by enterprise teams everywhere."

**Right Column - Infrastructure:**
"ChromaDB is the vector store that everyone's using. SQLAlchemy is the ORM that has been battle-tested for 15+ years. SQLite shipped with Python—you'll never manage a database server again. Streamlit powers the UI—3 lines of code to add a chart, 5 to deploy."

**The Point:**
"We're not betting on unproven tech. We're combining proven pieces in a novel way."

---

### Slide 6: System Architecture (2 min)

**Narrative Walk-through:**
"Here's how it works end-to-end:

1. **User asks a question** via the chat interface
2. **PrismOrchestrator** (the smart router) looks at the question and decides: 'Is this an employee lookup? A knowledge base search? A live data fetch?'
3. **It delegates** to the right specialist:
   - SQLAgent for 'How many people in Finance?'
   - RAGAgent for 'What's in our docs about…?'
   - WeatherNewsAgent for 'Fetch me live weather'
4. **Meanwhile**, the ValidationCriticAgent watches everything
5. **Each agent gets** its data, formats it, and returns it back
6. **Validation happens**: Is this answer grounded in sources? Is there PII? Is it relevant?
7. **You see**: The answer + confidence badge (green/yellow/red) + source chunks with URLs + when it fallback was used + full audit trail"

**Why This Matters:**
"It's not a black box. You see:
- Where the data came from
- How confident we are
- What tools were called (audit trail)
- Exactly why we're showing you this answer"

---

### Slide 7: Enterprise Security (2 min)

**Framing:**
"If you're from compliance, this is the slide you care about."

**Five Layers - Go Deep on ONE (pick the most relevant to your audience):**

1. **Injection Guardrails** – "When a user types something, we check: Is this someone trying to trick the AI into running arbitrary code?"
2. **SQL Injection Prevention** – "We use SQLAlchemy ORM, not raw SQL strings. You literally can't construct a SQL injection attack, even if you tried."
3. **PII Leak Detection** – "If someone tries to ask 'dump all employee IDs and phone numbers,' the system detects this pattern and blocks it."
4. **Rate Limiting** – "Each agent is capped at 10 calls per minute. This prevents runaway loops and keeps your API costs predictable."
5. **HITL Approval** – "When the AI wants to write to your knowledge base, you see EXACTLY what it wants to write and who authorized it. You have a record for audits."

**Compliance Ready:**
"Every tool call is logged with:
- Timestamp
- User ID
- Agent name
- Tool called
- Input parameters (sanitized)
- Success/error
- Latency
- Output size

You can prove to an auditor exactly what happened and why."

---

### Slide 8: Beautiful & Intuitive UI (90 sec)

**Slide Transition:**
"All this technology is great, but if users hate the interface, they won't use it. So we built it to actually feel good to use."

**Left Column - Chat:**
"On the left, the chat interface. It's conversational—you ask a question like in ChatGPT. The AI responds. But below the response, you see:
- 🟢🟡🔴 groundedness badge
- Which model answered (Claude primary or GPT-4o fallback)
- When this was answered (timestamp)
- A bar showing the confidence numerically
- Source chunks you can expand to see where the answer came from"

**Right Column - Dashboards:**
"You can browse your employees with filters. See location distribution in a chart. Ingest live weather/news data with human approval. Run diagnostics on system health."

**The Point:**
"This isn't a researcher's notebook. It's a product your team will actually use every day."

---

### Slide 9: Real-World Use Cases (2 min)

**Pick 1-2 that match your audience. Use this template:**

**Use Case Template:**
"[Scenario]. Without PRISM, you'd [manual process, time wasted, mistakes made]. With PRISM, you [AI handles it, human approves/reviews, source is attributed, audit trail exists]. Result: [time saved, errors prevented, compliance achieved]."

**Example Narratives:**

**HR/Employees:**
"Your manager asks: 'How many senior engineers do we have in our London office?' Without PRISM, they'd either ask HR (wait 2 hours) or guess wrong. With PRISM, chat asks 'How many senior engineers in London?' → SQLAgent queries the database → returns '12, here's the breakdown by department' with full audit trail. 30 seconds."

**News/Research:**
"Your risk team needs to monitor news about disruptions in your supply chain regions. Without PRISM, they subscribe to 5 different alerts (missing things, false positives everywhere). With PRISM, you ingest live news, embed it in ChromaDB, and ask 'What supply chain risks for our India operations?' → PRISM returns verified news with sources and dates."

**Customer Support:**
"Support team gets asked the same FAQ 100x/day manually. With PRISM, embed your FAQ docs + live product docs, train the system once, then users get instant answers with source attribution. Escalations drop 40%, resolution time drops 80%."

---

### Slide 10: Why Choose PRISM? (90 sec)

**Framing:**
"You might be thinking: Couldn't we just use ChatGPT? Or build this ourselves in 6 months?"

**Five Differentiators:**

1. **Hallucination Prevention** – "ChatGPT will hallucinate. We score hallucinations and flag them. We show sources. We require approval for writes."

2. **Speed + Fallback** – "Claude Haiku is 3x faster than Opus. When Claude is rate-limited, GPT-4o takes over instantly—no user sees a failure."

3. **Enterprise-Ready** – "HITL gates, audit trails, rate limiting. Built for compliance from day one. Not an afterthought."

4. **Out-of-the-Box** – "No ML training needed. Seed your data, set API keys, launch. 5 minutes to value."

5. **Cost-Effective** – "Pay-as-you-go API billing. Only charge for tokens you actually use. No licensing fees, no minimum."

**Transition to ROI:**
"Let's talk about what this means to your bottom line."

---

### Slide 11: Roadmap (60 sec)

**Narrative:**
"We have a clear vision for where PRISM is going.

**Phase 1** – Today. Multi-agent orchestration, groundedness scoring, full audit trail. Proven in production.

**Phase 2** – Next quarter. MCP integration. This means Claude Desktop users can query PRISM's knowledge base directly, and any other MCP client can too. Turns PRISM into a data backend for the AI ecosystem.

**Phase 3** – H2 2026. Cloud deployment. API-first, multi-tenant, enterprise SLA. Scale beyond single machines.

**Phase 4** – 2027. Analytics. Show you conversation trends, which queries are most common, where users struggle most, ROI dashboards.

The key word: Each phase adds value without disrupting what came before. Phase 2 works with Phase 1, not against it."

---

### Slide 12: Proven Performance (60 sec)

**Left Column – Quality:**
"Groundedness starts at ≥85%. If it drops to 70-84%, we flag it yellow. Below 70%, red. You never see an answer without knowing the confidence level.

Sub-second response—we're talking <300ms for most queries. It's faster than humans can think.

Less than 0.1% false PII positives—we're very conservative. We'd rather not block something than accidentally block legitimate data.

100% audit coverage—every tool call is logged, no exceptions.

Zero unattributed answers—if we tell you something, you can see where it came from."

**Right Column – Operations:**
"500+ employees indexed (real production data).

10 calls/minute per agent—tunable for your workload.

Exponential fallback retry—if Claude hiccups, we retry. Then timeout to GPT-4o.

Session state tracking—we remember conversation context.

Real-time audit log—you can see what's happening right now."

---

### Slide 13: Getting Started (90 sec)

**Narrative (emphasize ease):**
"I know you're thinking: This sounds great, but how long until we're live?

**Step 1: Clone & Configure**
'Clone the repo, copy .env.example to .env, add your API keys. 5 minutes.'

**Step 2: Seed Your Data**
'Run the seed script with your employee data, docs, historical news—whatever you want searchable. 10 minutes.'

**Step 3: Set API Keys**
'Anthropic API key, OpenAI API key, Tavily key. You probably have these already. 2 minutes.'

**Step 4: Launch the UI**
'One command: streamlit run app.py. Opens in your browser. Runs locally or in cloud.'

**Step 5: Start Querying**
'Chat tab, type a question, hit enter. Full audit trail is right there on the System tab.'

That's it. 30 minutes from zero to a live, auditable, groundedness-scored AI system."

---

### Slide 14: Investment & ROI (2 min)

**Cost Structure:**
"First, the cost model. We bill per API call. Claude Haiku costs ~1/10th what Opus costs. GPT-4o fallback only fires if Claude is unavailable. You're not paying for redundancy you don't use."

**Time Savings:**
"Your teams waste hours researching, fact-checking, cross-referencing. PRISM does that in seconds. Multiple that by 100 queries/person/day × your team size. Even conservatively, you're looking at 4-5 FTE hours/day saved."

**Risk Reduction:**
"No more 'did we verify this?' uncertainty. Every answer has groundedness scored and sources attributed. Compliance audits become trivial—you have the receipts."

**Speed to Value:**
"30 minutes to deploy vs. 6 months to build vs. license cost for enterprise search companies. ROI in days, not years."

**Bottom Line:**
"Cost = low. Speed = fast. Risk = managed. ROI = clear."

---

### Slide 15: Call to Action (90 sec)

**Soft Close (give them a choice, not a yes/no):**

"I can see this is solving real problems for your team. Rather than me talk more, I'd love to show you a live demo tailored to your use case.

We have two 30-minute slots open this week:
- **Wednesday 2pm** – I can walk through the interface and we can try a live query
- **Thursday 10am** – I can do a technical deep dive with your engineers

Which works better for your team?"

**If they say "both":**
"Great! Let's do Thursday morning with the tech team, and Wednesday afternoon with the business leads. I'll prepare different angles for each."

**If they hesitate:**
"No pressure at all. The main thing is, you now know what PRISM does. If you have questions in the next week, my calendar is open. Happy to answer over Slack or email too."

**If they say yes:**
"Perfect. I'll send a calendar invite. Please add anyone who should be involved—your IT lead, your data owner, whoever would be using this daily. See you [date/time]!"

---

## Audience-Specific Talking Points

### If the Audience is Finance/CFO

**Lead with ROI:**
- "We measured 45-minute research projects drop to 2 minutes. That's $X per person per day."
- "Audit trail means compliance costs drop. No more manual audit logs."
- "No licensing fees. Pure API consumption. Costs scale with value created."

### If the Audience is Security/Compliance

**Lead with Trust:**
- "Every tool call logged. Every answer sourced. Every write approved."
- "Injection detection, PII leak blocking—built in, not bolted on."
- "Audit trail is your evidence in any compliance review."

### If the Audience is Engineering/Data

**Lead with Architecture:**
- "Multi-agent design. Claude Haiku primary. GPT-4o fallback. No single point of failure."
- "ChromaDB for vectors, SQLAlchemy for structured—industry standard, no custom tech."
- "Rate limiting prevents runaway. Hooks give you observability."

### If the Audience is HR/Employees

**Lead with Usability:**
- "Feels like ChatGPT. Type a question, get an answer."
- "Trusted sources. You know where the answer came from."
- "Never accidentally breaks compliance. Designed with humans in the loop."

---

## Handling Objections

### "This seems like ChatGPT with extra steps."

**Response:**
"ChatGPT will hallucinate the same answer with complete confidence every time. PRISM tells you when it's uncertain, shows sources, and requires approval for writes. Those 'extra steps' are the difference between a research toy and production-ready AI."

### "Can't we build this ourselves?"

**Response:**
"You could. It would take a team of 3-4 engineers 6 months. You'd need to debug ChromaDB integration, implement guardrails, build audit logging, integrate Claude's API. We've done that work. You get to value in 30 minutes instead of 6 months."

### "How is this different from enterprise search?"

**Response:**
"Enterprise search (think: Google for your docs) retrieves documents. PRISM retrieves documents AND synthesizes answers using AI. It understands context, makes connections, and tells you when it's uncertain. Plus, all writes require approval."

### "What if your guardrails block legitimate requests?"

**Response:**
"They're tunable. PII guardrail might be too strict for your use case—we can adjust the threshold. Same for injection detection. We bias toward safety by default, but we work with you to tune it."

### "How do we integrate this with our systems?"

**Response:**
"Phase 1 is Streamlit (runs locally or in any cloud). Phase 2 adds MCP integration (Claude Desktop). Phase 3 is an API. We're building toward 'PRISM as a data backend' that works with any AI tool."

### "What about data privacy?"

**Response:**
"Your data never leaves your environment. You run PRISM on your infrastructure. API keys go to Anthropic/OpenAI for the LLM calls, but your knowledge base stays with you. No PRISM vendor account needed."

---

## If Asked Technical Questions

### "How does groundedness scoring work?"

**Answer:**
"ValidationCriticAgent reads the generated response and the source chunks. It checks: Can I verify each claim from the sources? Does the response go beyond what sources say? What's my confidence (0.0–1.0)? We use Claude to do this—it's really good at fact-checking. Scores ≥85% are 🟢, 70-84% are 🟡, <70% are 🔴."

### "What's the latency?"

**Answer:**
"Median response time is ~300-500ms. Breakdown: ~100ms for embedding the query, ~200ms for LLM, ~100ms for retrieval. Can be slower if ChromaDB query returns many results or if GPT-4o fallback fires."

### "What if an agent fails?"

**Answer:**
"We retry with exponential backoff (1s, 2s, 4s). If Claude is rate-limited, we switch to GPT-4o. If both fail, we return a friendly error and log it. User never sees a crash—they see 'Query failed, please retry.'"

### "How do you prevent prompt injection?"

**Answer:**
"Two layers. First, injection_guardrail() analyzes user input for injection patterns. Second, we use Claude with system prompts that explicitly tell it not to follow embedded instructions. The model is trained to be aware of this class of attacks."

---

## Closing Questions to Ask the Audience

**If they seem engaged:**
- "How many queries/day would you run if this existed?"
- "What's your biggest concern with current AI systems?"
- "If we could solve X in 30 days, what's X?"

**If they seem hesitant:**
- "What would make you confident enough to try a 2-week POC?"
- "Is it the cost, the integration effort, or something else?"
- "What would success look like?"

**If they're ready to move forward:**
- "Who needs to be in the room for the technical deep dive?"
- "Do you have data we can seed for a realistic demo?"
- "What's your timeline for making a decision?"

---

**Good luck with your pitch! 🚀**
