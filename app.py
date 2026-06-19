"""
PRISM — Persistent Retrieval & Intelligence Synthesis Machine
Streamlit Application  ·  v1.0
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
import uuid
from datetime import datetime
from typing import Any

# ── Path setup (allow running from C:/prism directly) ─────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

# ── Page config MUST be the first Streamlit call ──────────────────────────────
st.set_page_config(
    page_title="PRISM",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "PRISM — Persistent Retrieval & Intelligence Synthesis Machine v1.0",
    },
)

# ── CSS: modern light theme with vibrant accents ────────────────────────────
st.markdown("""
<style>
/* ── Base ── */
.stApp { background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%); color: #1a202c; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #ffffff 0%, #f0f4f8 100%); border-right: 2px solid #e2e8f0; }

/* ── PRISM header gradient ── */
.prism-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    border: none;
    border-radius: 16px;
    padding: 24px 32px;
    margin-bottom: 24px;
    box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
}
.prism-title {
    font-size: 32px; font-weight: 900; letter-spacing: -1px;
    color: #ffffff;
    margin: 0;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
.prism-subtitle {
    font-size: 12px; color: rgba(255, 255, 255, 0.9); margin-top: 4px;
    letter-spacing: 2px; text-transform: uppercase; font-weight: 600;
}

/* ── Badge system ── */
.badge {
    display: inline-block; padding: 6px 12px;
    border-radius: 24px; font-size: 12px; font-weight: 700;
    margin: 4px; vertical-align: middle;
}
.badge-green  { background: #dcfce7; color: #166534; border: 1px solid #86efac; }
.badge-yellow { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }
.badge-red    { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
.badge-blue   { background: #dbeafe; color: #1e40af; border: 1px solid #93c5fd; }
.badge-purple { background: #e9d5ff; color: #6b21a8; border: 1px solid #d8b4fe; }
.badge-grey   { background: #f3f4f6; color: #4b5563; border: 1px solid #d1d5db; }

/* ── Chat bubbles ── */
.user-bubble {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border: none;
    border-radius: 16px;
    padding: 14px 18px;
    margin: 8px 0;
    color: white;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}
.assistant-bubble {
    background: #ffffff;
    border: 2px solid #667eea;
    border-left: 4px solid #667eea;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 8px 0;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

/* ── Stat cards ── */
.stat-card {
    background: linear-gradient(135deg, #ffffff 0%, #f8fafb 100%);
    border: 2px solid #667eea;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    margin: 8px 0;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
}
.stat-val { font-size: 28px; font-weight: 900; color: #667eea; line-height: 1.1; }
.stat-lbl { font-size: 12px; color: #6b7280; margin-top: 4px; font-weight: 600; }

/* ── Source cards ── */
.source-card {
    background: #f9fafb;
    border: 2px solid #e5e7eb;
    border-left: 4px solid #667eea;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 8px 0;
    font-size: 13px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.source-card b { color: #667eea; font-weight: 700; }

/* ── Tool audit ── */
.audit-row {
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 8px 12px;
    margin: 4px 0;
    font-size: 12px;
    font-family: 'Monaco', monospace;
    color: #1f2937;
}
.audit-ok    { border-left: 4px solid #22c55e; background: #f0fdf4; }
.audit-block { border-left: 4px solid #ef4444; background: #fef2f2; }
.audit-call  { border-left: 4px solid #667eea; background: #f0f4ff; }

/* ── HITL panel ── */
.hitl-panel {
    background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
    border: 2px solid #fcd34d;
    border-radius: 12px;
    padding: 16px;
    margin: 12px 0;
    box-shadow: 0 4px 12px rgba(253, 224, 71, 0.2);
}
.hitl-title { color: #92400e; font-weight: 800; font-size: 16px; }

/* ── Progress bar override ── */
.stProgress > div > div { background: linear-gradient(90deg, #667eea, #764ba2); }

/* ── Tab styling ── */
.stTabs [role="tab"] { font-size: 14px; font-weight: 700; color: #4b5563; }
.stTabs [aria-selected="true"] { color: #667eea; border-bottom-color: #667eea; }

/* ── Groundedness bar ── */
.g-bar-wrap {
    background: #e5e7eb;
    border-radius: 4px;
    height: 8px;
    width: 100%;
    margin: 6px 0;
}
.g-bar-fill {
    height: 8px;
    border-radius: 4px;
    transition: width 0.4s ease;
}

/* ── Additional styling ── */
.stButton > button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
    border: none !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 16px rgba(102, 126, 234, 0.3) !important;
}
</style>
""", unsafe_allow_html=True)

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(name)s  %(levelname)s  %(message)s")
logger = logging.getLogger("prism.app")


# ── Lazy imports (after page config) ─────────────────────────────────────────

@st.cache_resource(show_spinner="Loading PRISM...")
def _load_resources():
    """Load heavy resources once. Cached across reruns."""
    from config.settings import get_settings
    from db.session import get_sync_engine
    from models.employee import Base, init_db

    settings = get_settings()
    init_db(settings.database_url)
    return settings


# ── Session state initialisation ─────────────────────────────────────────────

def _init_state():
    defaults = {
        "session_id":            str(uuid.uuid4()),
        "messages":              [],   # [{role, content, sources, score, audit, fallback, ts}]
        "nexus_context":         None,
        "pending_state_json":    None,
        "pending_interruptions": None,
        "pending_tool_name":     None,
        "total_input_tokens":    0,
        "total_output_tokens":   0,
        "turn_count":            0,
        "fallback_count":        0,
        "guardrail_events":      [],   # [{type, info, ts}]
        "session_audit_log":     [],   # all ToolAuditEntry across turns
        "api_keys_set":          False,
        "theme_accent":          "#667eea",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


def _get_nexus() -> "NexusContext":
    """Get or create the NexusContext for this session."""
    if st.session_state.nexus_context is None:
        from models.contracts import NexusContext
        st.session_state.nexus_context = NexusContext(
            user_id=st.session_state.session_id[:8],
            conversation_id=st.session_state.session_id,
        )
    return st.session_state.nexus_context


# ── Helper: groundedness badge ────────────────────────────────────────────────

def _score_badge(score: float | None) -> str:
    if score is None:
        return '<span class="badge badge-grey">Score N/A</span>'
    if score >= 0.85:
        return f'<span class="badge badge-green">🟢 {score:.0%} Grounded</span>'
    if score >= 0.70:
        return f'<span class="badge badge-yellow">🟡 {score:.0%} Partial</span>'
    return f'<span class="badge badge-red">🔴 {score:.0%} Flagged</span>'


def _score_bar(score: float | None) -> str:
    if score is None:
        return ""
    pct = int(score * 100)
    color = "#3fb950" if score >= 0.85 else "#d29922" if score >= 0.70 else "#f85149"
    return (
        f'<div class="g-bar-wrap">'
        f'<div class="g-bar-fill" style="width:{pct}%;background:{color};"></div>'
        f'</div>'
    )


def _fallback_badge(used: bool) -> str:
    if used:
        return '<span class="badge badge-purple">⚡ GPT-4o Fallback</span>'
    return '<span class="badge badge-blue">✦ Claude Primary</span>'


# ── Sidebar ───────────────────────────────────────────────────────────────────

def _render_sidebar():
    with st.sidebar:
        # Header
        st.markdown("""
        <div style="text-align:center;padding:16px 0 12px;background:linear-gradient(135deg, #667eea 0%, #764ba2 100%);border-radius:12px;margin-bottom:12px;">
            <div style="font-size:40px;">🔮</div>
            <div style="font-size:20px;font-weight:900;color:#ffffff;margin-top:4px;">PRISM</div>
            <div style="font-size:11px;color:rgba(255, 255, 255, 0.9);letter-spacing:1.5px;margin-top:4px;font-weight:600;">
                INTELLIGENT SYNTHESIS
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.divider()

        # ── API Keys ──────────────────────────────────────────────────────────
        with st.expander("🔑 API Keys", expanded=not st.session_state.api_keys_set):
            ak = st.text_input("Anthropic API Key", type="password",
                               value=os.environ.get("ANTHROPIC_API_KEY", ""),
                               placeholder="sk-ant-...")
            ok = st.text_input("OpenAI API Key", type="password",
                               value=os.environ.get("OPENAI_API_KEY", ""),
                               placeholder="sk-...")
            tk = st.text_input("Tavily API Key", type="password",
                               value=os.environ.get("TAVILY_API_KEY", ""),
                               placeholder="tvly-...")
            if st.button("Save Keys", use_container_width=True, type="primary"):
                if ak: os.environ["ANTHROPIC_API_KEY"] = ak
                if ok: os.environ["OPENAI_API_KEY"]   = ok
                if tk: os.environ["TAVILY_API_KEY"]    = tk
                # Reload settings singleton
                from config.settings import get_settings
                get_settings.cache_clear()
                get_settings()
                st.session_state.api_keys_set = bool(ak)
                st.success("Keys saved!")
                st.rerun()

        keys_ok = bool(os.environ.get("ANTHROPIC_API_KEY"))
        if keys_ok:
            st.success("✅ Anthropic key active")
        else:
            st.warning("⚠️ Set Anthropic API key to start")

        st.divider()

        # ── Session stats ─────────────────────────────────────────────────────
        st.markdown("**📊 Session Stats**")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                f'<div class="stat-card"><div class="stat-val">{st.session_state.turn_count}</div>'
                f'<div class="stat-lbl">Turns</div></div>', unsafe_allow_html=True
            )
            st.markdown(
                f'<div class="stat-card"><div class="stat-val">'
                f'{st.session_state.total_input_tokens:,}</div>'
                f'<div class="stat-lbl">Input Tokens</div></div>', unsafe_allow_html=True
            )
        with c2:
            st.markdown(
                f'<div class="stat-card"><div class="stat-val">'
                f'{st.session_state.fallback_count}</div>'
                f'<div class="stat-lbl">Fallbacks</div></div>', unsafe_allow_html=True
            )
            st.markdown(
                f'<div class="stat-card"><div class="stat-val">'
                f'{st.session_state.total_output_tokens:,}</div>'
                f'<div class="stat-lbl">Output Tokens</div></div>', unsafe_allow_html=True
            )

        st.divider()

        # ── Knowledge base summary ─────────────────────────────────────────────
        st.markdown("**🗄️ Knowledge Base**")
        try:
            from db.chroma_client import get_weather_news_collection
            col = get_weather_news_collection()
            count = col.count()
            st.metric("Chunks stored", count)
            if count == 0:
                st.caption("Empty — use the Knowledge Base tab to ingest data")
        except Exception:
            st.caption("KB unavailable")

        st.divider()

        # ── Tool audit feed (current turn) ────────────────────────────────────
        st.markdown("**⚙️ Tool Calls (this turn)**")
        ctx = st.session_state.nexus_context
        if ctx and ctx.tool_audit_log:
            for entry in ctx.tool_audit_log[-6:]:
                css = "audit-ok" if entry.status == "completed" else (
                    "audit-block" if entry.status == "blocked" else "audit-call"
                )
                lat = f" {entry.latency_ms:.0f}ms" if entry.latency_ms else ""
                st.markdown(
                    f'<div class="audit-row {css}">'
                    f'<b>{entry.agent_name}</b> → <code>{entry.tool_name}</code>'
                    f'<span style="color:#8b949e;float:right;">{entry.status}{lat}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No tool calls yet")

        st.divider()

        # ── Guardrail events ──────────────────────────────────────────────────
        st.markdown("**🛡️ Guardrail Events**")
        events = st.session_state.guardrail_events[-4:]
        if events:
            for ev in reversed(events):
                icon = "🔴" if ev["triggered"] else "🟢"
                st.caption(f"{icon} `{ev['type']}` — {ev['info'][:50]}")
        else:
            st.caption("No guardrail events")

        st.divider()

        # ── Controls ──────────────────────────────────────────────────────────
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.turn_count = 0
            st.session_state.total_input_tokens = 0
            st.session_state.total_output_tokens = 0
            st.session_state.guardrail_events = []
            st.session_state.session_audit_log = []
            st.session_state.nexus_context = None
            st.session_state.pending_state_json = None
            st.session_state.pending_interruptions = None
            st.rerun()

        if st.button("🔄 New Session", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

        st.caption(f"Session: `{st.session_state.session_id[:8]}…`")


# ── HITL approval panel ───────────────────────────────────────────────────────

def _render_hitl_panel():
    if not st.session_state.pending_interruptions:
        return

    st.markdown("""
    <div class="hitl-panel">
        <div class="hitl-title">⏸️ Human Approval Required</div>
        <div style="color:#8b949e;font-size:13px;margin-top:4px;">
            PRISM needs your approval before writing to the knowledge base.
        </div>
    </div>
    """, unsafe_allow_html=True)

    for idx, interruption in enumerate(st.session_state.pending_interruptions):
        with st.expander(
            f"📋 Approval Request #{idx + 1}: `{interruption.tool_name}`",
            expanded=True
        ):
            # Show what the agent wants to write
            args_display = {}
            try:
                args_display = json.loads(interruption.arguments) if isinstance(
                    interruption.arguments, str
                ) else interruption.arguments or {}
            except Exception:
                args_display = {"raw": str(interruption.arguments)}

            st.markdown("**Agent:** " + getattr(getattr(interruption, "agent", None), "name", "Unknown"))
            st.markdown("**Tool:** `" + interruption.tool_name + "`")
            st.markdown("**Arguments:**")
            st.json(args_display)

            col1, col2 = st.columns(2)
            with col1:
                if st.button(
                    "✅ Approve — Write to KB",
                    key=f"approve_{idx}_{st.session_state.session_id[:8]}",
                    use_container_width=True, type="primary"
                ):
                    _resume_hitl(interruption, approved=True)
                    st.rerun()
            with col2:
                if st.button(
                    "❌ Reject",
                    key=f"reject_{idx}_{st.session_state.session_id[:8]}",
                    use_container_width=True
                ):
                    _resume_hitl(interruption, approved=False)
                    st.rerun()


def _resume_hitl(interruption, approved: bool):
    from utils.async_runner import run_async
    from prism_agents.orchestrator import prism_orchestrator

    try:
        from agents.run_state import RunState
        from agents import Runner

        state_json = st.session_state.pending_state_json
        if not state_json:
            st.error("No pending state found — session may have expired.")
            return

        state = RunState.from_json(state_json)
        session = None
        try:
            from db.session import get_prism_session
            session = get_prism_session(st.session_state.session_id)
        except Exception:
            pass

        if approved:
            state.approve(interruption)
        else:
            state.reject(interruption, rejection_message="User rejected knowledge base write.")

        async def _resume():
            kwargs = dict(input=state)
            if session:
                kwargs["session"] = session
            return await Runner.run(prism_orchestrator, **kwargs)

        result = run_async(_resume())

        # Clear pending state
        st.session_state.pending_state_json = None
        st.session_state.pending_interruptions = None
        st.session_state.pending_tool_name = None

        final = getattr(result, "final_output", str(result))
        st.session_state.messages.append({
            "role": "assistant",
            "content": str(final),
            "sources": [],
            "score": None,
            "fallback": False,
            "ts": datetime.utcnow().isoformat(),
            "audit": [],
        })

    except Exception as exc:
        st.error(f"Resume failed: {exc}")
        logger.exception("HITL resume error")


# ── Render a single assistant message ─────────────────────────────────────────

def _render_message(msg: dict):
    role = msg["role"]
    content = msg.get("content", "")
    with st.chat_message(role, avatar="🔮" if role == "assistant" else "👤"):
        st.markdown(content)

        if role == "assistant":
            meta_cols = st.columns([2, 2, 2, 4])
            score = msg.get("score")
            with meta_cols[0]:
                st.markdown(_score_badge(score), unsafe_allow_html=True)
            with meta_cols[1]:
                st.markdown(_fallback_badge(msg.get("fallback", False)), unsafe_allow_html=True)
            with meta_cols[2]:
                ts = msg.get("ts", "")
                if ts:
                    st.caption(ts[11:19] + " UTC")

            if score is not None:
                st.markdown(_score_bar(score), unsafe_allow_html=True)

            # Source chunks
            sources = msg.get("sources", [])
            if sources:
                with st.expander(f"📎 {len(sources)} source chunk(s)"):
                    for s in sources:
                        rel = s.get("relevance_score", 0)
                        bar_color = "#3fb950" if rel >= 0.7 else "#d29922"
                        st.markdown(
                            f'<div class="source-card">'
                            f'<b>📍 {s.get("location","?")} · {s.get("topic","?")} · '
                            f'{rel:.0%} match</b><br>'
                            f'<span style="color:#8b949e;">'
                            f'{str(s.get("text",""))[:240]}…</span><br>'
                            f'<small style="color:#667eea;">{s.get("source_url","")}</small>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

            # Unsupported claims (if validation flagged any)
            claims = msg.get("unsupported_claims", [])
            if claims:
                with st.expander(f"⚠️ {len(claims)} unsupported claim(s) flagged"):
                    for c in claims:
                        st.warning(c)


# ── Core query runner ─────────────────────────────────────────────────────────

def _run_query(user_input: str) -> dict:
    """Execute one PRISM turn. Returns message dict to append."""
    from models.contracts import (
        InputGuardrailTripwireTriggered,
        OutputGuardrailTripwireTriggered,
    )
    from prism_agents.orchestrator import run_with_fallback
    from utils.async_runner import run_async

    ctx = _get_nexus()
    ctx.reset_turn()

    session = None
    try:
        from db.session import get_prism_session
        session = get_prism_session(st.session_state.session_id)
    except Exception:
        pass

    start = time.monotonic()
    result_msg: dict = {
        "role": "assistant",
        "content": "",
        "sources": [],
        "score": None,
        "fallback": False,
        "unsupported_claims": [],
        "ts": datetime.utcnow().isoformat(),
        "audit": [],
    }

    try:
        result, used_fallback = run_async(
            run_with_fallback(
                user_input=user_input,
                context=ctx,
                conversation_id=st.session_state.session_id,
                session=session,
            )
        )

        result_msg["fallback"] = used_fallback
        if used_fallback:
            st.session_state.fallback_count += 1

        # HITL interruptions?
        interruptions = getattr(result, "interruptions", None)
        if interruptions:
            try:
                state = result.to_state()
                st.session_state.pending_state_json = state.to_json()
            except Exception:
                st.session_state.pending_state_json = None
            st.session_state.pending_interruptions = interruptions
            st.session_state.pending_tool_name = interruptions[0].tool_name if interruptions else None
            result_msg["content"] = (
                "⏸️ **Approval needed** before writing to the knowledge base. "
                "See the approval panel above."
            )
            return result_msg

        # Normal response
        final_output = getattr(result, "final_output", None) or str(result)
        result_msg["content"] = str(final_output)

        # Pull validation report from context
        if ctx.validation_history:
            report = ctx.validation_history[-1]
            result_msg["score"] = report.groundedness_score
            result_msg["unsupported_claims"] = report.unsupported_claims or []

            # Revision loop tracking
            if not report.approved:
                ctx.revision_count += 1

        # Retrieval chunks
        if ctx.retrieval_chunks:
            result_msg["sources"] = [c.model_dump() for c in ctx.retrieval_chunks]

        # Token usage
        usage = getattr(getattr(result, "usage", None), "__dict__", {})
        st.session_state.total_input_tokens  += usage.get("input_tokens", 0)
        st.session_state.total_output_tokens += usage.get("output_tokens", 0)

        # Audit log
        result_msg["audit"] = [e.model_dump() for e in ctx.tool_audit_log]
        st.session_state.session_audit_log.extend(result_msg["audit"])

        elapsed = time.monotonic() - start
        logger.info("Turn completed in %.2fs | score=%.2f | fallback=%s",
                    elapsed, result_msg.get("score") or 0, used_fallback)

    except InputGuardrailTripwireTriggered as e:
        info = getattr(getattr(e, "guardrail_result", None), "output", None)
        detail = getattr(info, "output_info", str(e)) if info else str(e)
        result_msg["content"] = f"🛡️ **Query blocked:** {detail}"
        st.session_state.guardrail_events.append({
            "type": "input",
            "info": detail,
            "triggered": True,
            "ts": datetime.utcnow().isoformat(),
        })

    except OutputGuardrailTripwireTriggered as e:
        info = getattr(getattr(e, "guardrail_result", None), "output", None)
        detail = getattr(info, "output_info", str(e)) if info else str(e)
        result_msg["content"] = "🛡️ **Response blocked** — safety guardrail triggered. Please rephrase."
        st.session_state.guardrail_events.append({
            "type": "output",
            "info": detail,
            "triggered": True,
            "ts": datetime.utcnow().isoformat(),
        })

    except Exception as exc:
        result_msg["content"] = f"❌ **Error:** {exc}"
        logger.exception("Query error")

    return result_msg


# ── Tab: Chat ─────────────────────────────────────────────────────────────────

def _tab_chat():
    # PRISM header
    st.markdown("""
    <div class="prism-header">
        <div class="prism-title">🔮 PRISM</div>
        <div class="prism-subtitle">Persistent Retrieval &amp; Intelligence Synthesis Machine</div>
    </div>
    """, unsafe_allow_html=True)

    # HITL panel (renders above chat if pending)
    _render_hitl_panel()

    # Revision escalation warning
    ctx = st.session_state.nexus_context
    if ctx and ctx.revision_count >= 2:
        st.error(
            f"⚠️ **Human review required** — this response has failed groundedness "
            f"validation {ctx.revision_count} times. The answer below may contain "
            f"unsupported claims. Please verify manually.",
            icon="🚨",
        )

    # Chat history
    for msg in st.session_state.messages:
        _render_message(msg)

    # ── Input ─────────────────────────────────────────────────────────────────
    keys_ready = bool(os.environ.get("ANTHROPIC_API_KEY"))
    placeholder = "Ask about employees, weather, or news…" if keys_ready else "Set API key in sidebar →"

    if user_input := st.chat_input(placeholder, disabled=not keys_ready):
        # Show user message immediately
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "ts": datetime.utcnow().isoformat(),
        })
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_input)

        # Run PRISM with a spinner
        with st.chat_message("assistant", avatar="🔮"):
            with st.spinner("🔮 PRISM is thinking…"):
                response = _run_query(user_input)

            st.session_state.turn_count += 1
            st.session_state.messages.append(response)
            st.rerun()

    # ── Example queries ────────────────────────────────────────────────────────
    if not st.session_state.messages:
        st.markdown("---")
        st.markdown("**💡 Try these example queries:**")
        examples = [
            "How many employees work in Mumbai?",
            "What is the weather like in Bangalore today?",
            "List all engineers in the London office.",
            "What is the latest news from New York?",
            "Who works in the Finance department in Delhi?",
            "Fetch and store live weather for Singapore.",
        ]
        cols = st.columns(3)
        for i, ex in enumerate(examples):
            with cols[i % 3]:
                if st.button(ex, key=f"ex_{i}", use_container_width=True):
                    st.session_state.messages.append({
                        "role": "user",
                        "content": ex,
                        "ts": datetime.utcnow().isoformat(),
                    })
                    with st.spinner("🔮 PRISM is thinking…"):
                        response = _run_query(ex)
                    st.session_state.turn_count += 1
                    st.session_state.messages.append(response)
                    st.rerun()


# ── Tab: Knowledge Base ───────────────────────────────────────────────────────

def _tab_knowledge_base():
    st.header("🗄️ Knowledge Base Explorer")

    try:
        from db.chroma_client import get_weather_news_collection
        from constants import LOCATIONS
        col = get_weather_news_collection()
        total = col.count()
    except Exception as e:
        st.error(f"Chroma unavailable: {e}")
        return

    # Stats row
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Chunks", total)
    c2.metric("Locations Covered", "—")
    c3.metric("Collection", "weather_news")

    st.divider()

    # ── Live Ingest ───────────────────────────────────────────────────────────
    st.subheader("📥 Ingest Live Data (Tavily → Chroma)")
    with st.form("ingest_form"):
        loc = st.selectbox("Location", LOCATIONS)
        submitted = st.form_submit_button("🌐 Fetch & Ingest (requires approval)", type="primary")

    if submitted:
        if not os.environ.get("TAVILY_API_KEY"):
            st.error("Set your Tavily API key in the sidebar first.")
        elif not os.environ.get("ANTHROPIC_API_KEY"):
            st.error("Set your Anthropic API key in the sidebar first.")
        else:
            st.info(
                f"Queuing ingest for **{loc}**. "
                "Switch to the Chat tab and approve the HITL prompt when it appears."
            )
            # Trigger via chat to go through the full agent pipeline
            st.session_state.messages.append({
                "role": "user",
                "content": f"Fetch and store the latest weather and news for {loc}.",
                "ts": datetime.utcnow().isoformat(),
            })
            with st.spinner(f"Fetching data for {loc}…"):
                response = _run_query(f"Fetch and store the latest weather and news for {loc}.")
            st.session_state.turn_count += 1
            st.session_state.messages.append(response)
            st.rerun()

    st.divider()

    # ── Chunk Browser ─────────────────────────────────────────────────────────
    st.subheader("🔍 Browse Chunks")
    if total == 0:
        st.info("No chunks in the knowledge base yet. Use the ingest form above.")
        return

    fcol1, fcol2 = st.columns(2)
    with fcol1:
        filter_loc = st.selectbox(
            "Filter by Location", ["All"] + list(LOCATIONS), key="kb_loc"
        )
    with fcol2:
        filter_topic = st.selectbox(
            "Filter by Topic", ["All", "weather", "news"], key="kb_topic"
        )

    try:
        where: dict | None = None
        conditions = []
        if filter_loc != "All":
            conditions.append({"location": {"$eq": filter_loc}})
        if filter_topic != "All":
            conditions.append({"topic": {"$eq": filter_topic}})

        if len(conditions) == 2:
            where = {"$and": conditions}
        elif len(conditions) == 1:
            where = conditions[0]

        results = col.get(
            where=where,
            include=["documents", "metadatas"],
            limit=20,
        )

        docs  = results.get("documents", [])
        metas = results.get("metadatas", [])
        ids   = results.get("ids", [])

        st.caption(f"Showing {len(docs)} of {total} chunks")

        for doc, meta, cid in zip(docs, metas, ids):
            loc_v   = meta.get("location", "?")
            topic_v = meta.get("topic", "?")
            date_v  = meta.get("published_date", "")
            url_v   = meta.get("source_url", "")
            with st.expander(f"📄 [{topic_v.upper()}] {loc_v} — {date_v}"):
                st.markdown(f"**ID:** `{cid}`")
                st.markdown(f"**Source:** {url_v}")
                st.markdown("---")
                st.write(doc)

    except Exception as exc:
        st.error(f"Browse error: {exc}")


# ── Tab: Employees ────────────────────────────────────────────────────────────

def _tab_employees():
    st.header("👥 Employee Directory")

    try:
        from db.session import get_db_session
        from models.employee import Employee
        from constants import DEPARTMENTS, LOCATIONS
        import pandas as pd
    except Exception as e:
        st.error(f"DB unavailable: {e}")
        return

    # ── Search form ────────────────────────────────────────────────────────────
    with st.form("emp_search"):
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            name_q = st.text_input("Name (partial match)", placeholder="e.g. Priya")
        with r1c2:
            dept_q = st.selectbox("Department", ["All"] + DEPARTMENTS)

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            loc_q = st.selectbox("Location", ["All"] + LOCATIONS)
        with r2c2:
            age_min = st.number_input("Age min", min_value=22, max_value=65, value=22)
        with r2c3:
            age_max = st.number_input("Age max", min_value=22, max_value=65, value=65)
        with r2c4:
            limit = st.number_input("Max results", min_value=10, max_value=500, value=50)

        submitted = st.form_submit_button("🔍 Search", type="primary")

    if submitted:
        session = get_db_session()
        try:
            q = session.query(Employee)
            if name_q.strip():
                q = q.filter(Employee.name.ilike(f"%{name_q.strip()}%"))
            if dept_q != "All":
                q = q.filter(Employee.department == dept_q)
            if loc_q != "All":
                q = q.filter(Employee.office_location == loc_q)
            q = q.filter(Employee.age >= age_min, Employee.age <= age_max)
            emps = q.limit(int(limit)).all()
        finally:
            session.close()

        if not emps:
            st.info("No employees matched the search criteria.")
        else:
            import pandas as pd
            df = pd.DataFrame([{
                "ID": e.employee_id, "Name": e.name, "Age": e.age,
                "Department": e.department, "Location": e.office_location,
            } for e in emps])
            st.markdown(f"**{len(df)} result(s)**")
            st.dataframe(
                df, use_container_width=True,
                column_config={
                    "ID": st.column_config.NumberColumn("ID", width="small"),
                    "Age": st.column_config.NumberColumn("Age", width="small"),
                },
            )

    st.divider()

    # ── Distribution chart ───────────────────────────────────────────────────
    st.subheader("📊 Location Distribution")
    try:
        from sqlalchemy import text as sqltxt
        from db.session import get_sync_engine
        import pandas as pd

        engine = get_sync_engine()
        with engine.connect() as conn:
            rows = conn.execute(sqltxt(
                "SELECT office_location as Location, COUNT(*) as Employees "
                "FROM employees GROUP BY office_location ORDER BY Employees DESC"
            )).fetchall()
        df2 = pd.DataFrame([dict(r._mapping) for r in rows]).set_index("Location")
        st.bar_chart(df2, use_container_width=True, color="#667eea")
    except Exception as e:
        st.caption(f"Chart unavailable: {e}")


# ── Tab: System ───────────────────────────────────────────────────────────────

def _tab_system():
    st.header("📊 System & Traces")

    # ── Config overview ───────────────────────────────────────────────────────
    st.subheader("⚙️ Configuration")
    try:
        from config.settings import settings
        from constants import (
            EMBEDDING_MODEL, GROUNDEDNESS_THRESHOLD,
            MAX_REVISION_CYCLES, PRISM_VERSION,
        )
        cfg_data = {
            "PRISM Version": PRISM_VERSION,
            "Embedding Model": EMBEDDING_MODEL,
            "Groundedness Threshold": f"{GROUNDEDNESS_THRESHOLD:.0%}",
            "Max Revision Cycles": MAX_REVISION_CYCLES,
            "Environment": settings.prism_env,
            "Database": settings.database_url,
            "Chroma Path": settings.chroma_persist_path,
        }
        cols = st.columns(2)
        for i, (k, v) in enumerate(cfg_data.items()):
            with cols[i % 2]:
                st.markdown(f"**{k}:** `{v}`")
    except Exception as e:
        st.error(f"Config error: {e}")

    st.divider()

    # ── Session trace metadata ─────────────────────────────────────────────────
    st.subheader("🔍 Session Trace Metadata")
    trace_meta = {
        "session_id":         st.session_state.session_id,
        "workflow_name":      "PRISM Conversational Query",
        "turn_count":         st.session_state.turn_count,
        "total_input_tokens": st.session_state.total_input_tokens,
        "total_output_tokens":st.session_state.total_output_tokens,
        "fallback_count":     st.session_state.fallback_count,
    }
    st.json(trace_meta)

    st.divider()

    # ── Full audit log ─────────────────────────────────────────────────────────
    st.subheader("⚙️ Full Tool Audit Log")
    log = st.session_state.session_audit_log
    if not log:
        st.caption("No tool calls recorded yet.")
    else:
        import pandas as pd
        df = pd.DataFrame(log)
        cols_show = [c for c in ["agent_name","tool_name","status","latency_ms","timestamp"] if c in df.columns]
        st.dataframe(df[cols_show], use_container_width=True)

    st.divider()

    # ── Guardrail event history ───────────────────────────────────────────────
    st.subheader("🛡️ Guardrail Event History")
    events = st.session_state.guardrail_events
    if not events:
        st.caption("No guardrail events this session.")
    else:
        import pandas as pd
        st.dataframe(pd.DataFrame(events), use_container_width=True)

    st.divider()

    # ── Phase 2 MCP extension stub ────────────────────────────────────────────
    st.subheader("🔌 Phase 2: MCP Extension Point")
    st.info(
        "**Phase 2 MCP** will expose PRISM's knowledge tools as MCP tool handlers, "
        "enabling Claude Desktop and any MCP-compatible host to query the PRISM knowledge base. "
        "Zero changes to Phase 1 agents, tools, guardrails, or Streamlit will be required.",
        icon="🚀",
    )
    st.code("""
# Future: mcp_server.py (new file only)
# agents/orchestrator.py — single addition:
from agents.mcp import MCPServerStdio

prism_mcp_server = MCPServerStdio(
    name="PRISMDataServer",
    params={"command": "python", "args": ["mcp_server.py"]},
)
# Add mcp_servers=[prism_mcp_server] to prism_orchestrator
    """, language="python")


# ── Main entry point ──────────────────────────────────────────────────────────

def main():
    # Load heavy resources (cached)
    try:
        _load_resources()
    except Exception as e:
        st.error(f"Startup error: {e}")
        st.stop()

    _render_sidebar()

    # Tabs
    tab_chat, tab_kb, tab_emp, tab_sys = st.tabs([
        "💬 Chat",
        "🗄️ Knowledge Base",
        "👥 Employees",
        "📊 System",
    ])

    with tab_chat:
        _tab_chat()
    with tab_kb:
        _tab_knowledge_base()
    with tab_emp:
        _tab_employees()
    with tab_sys:
        _tab_system()


if __name__ == "__main__":
    main()
