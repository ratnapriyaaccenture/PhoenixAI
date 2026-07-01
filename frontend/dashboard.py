"""
PhoenixAI — Streamlit Dashboard
Run: streamlit run frontend/dashboard.py
"""

import json
import sys
import time
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ── path setup ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

import config
from db.atlas_client import get_collection, get_db, ping
from db.timeseries_store import get_confidence_history
from db.vector_store import get_all_rules, search_similar_rules

# ── page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PhoenixAI",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
  .metric-card {
      background: #0e1117; border: 1px solid #21262d;
      border-radius: 10px; padding: 16px; text-align: center;
  }
  .phase-done   { color: #3fb950; font-weight: 700; }
  .phase-run    { color: #d29922; font-weight: 700; }
  .phase-wait   { color: #6e7681; }
  .go-badge     { background:#238636; color:#fff; border-radius:8px; padding:4px 14px; font-size:1.2rem; font-weight:700; }
  .notready-badge { background:#da3633; color:#fff; border-radius:8px; padding:4px 14px; font-size:1.2rem; font-weight:700; }
  .cond-badge   { background:#9e6a03; color:#fff; border-radius:8px; padding:4px 14px; font-size:1.2rem; font-weight:700; }
  hr { border-color: #21262d; }
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.image("https://www.mongodb.com/assets/images/global/leaf.svg", width=40)
    st.markdown("## 🔥 PhoenixAI")
    st.caption("Agentic Legacy System DNA Extractor & Shadow Migration Platform")
    st.markdown("---")

    mongodb_ok = ping()
    st.markdown(
        f"**MongoDB Atlas:** {'🟢 Connected' if mongodb_ok else '🔴 Disconnected'}"
    )
    st.markdown("---")

    st.markdown("### Run Pipeline")
    txn_file = Path(ROOT / "sample_legacy" / "sample_transactions.json")
    default_txns = json.loads(txn_file.read_text()) if txn_file.exists() else []
    st.caption(f"{len(default_txns)} employees loaded")

    run_btn = st.button("🚀 Launch PhoenixAI Pipeline", use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown("### Session")
    session_id = st.text_input("Session ID (leave blank for latest)", value="")

    st.markdown("---")
    st.markdown("### DNA Vector Search")
    search_q = st.text_input("Search business rules...", placeholder="weekend overtime")
    search_btn = st.button("Search", use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# PIPELINE EXECUTION (in-process for demo simplicity)
# ════════════════════════════════════════════════════════════════════════════
if run_btn:
    from agents.orchestrator import run_pipeline

    log_box    = st.empty()
    log_lines  = []
    result_box = st.empty()

    def cb(msg):
        log_lines.append(msg)
        log_box.code("\n".join(log_lines[-30:]), language="")

    with st.spinner("Pipeline running — watch the live log..."):
        result = run_pipeline(default_txns, progress_callback=cb)

    st.session_state["last_result"]    = result
    st.session_state["last_session_id"] = result["session_id"]
    st.success(f"Pipeline complete! Session: {result['session_id']}")
    time.sleep(0.5)
    st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# RESOLVE SESSION
# ════════════════════════════════════════════════════════════════════════════
active_session = session_id.strip() or st.session_state.get("last_session_id", "")
last_result    = st.session_state.get("last_result", {})

# ════════════════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════════════════
st.markdown("# 🔥 PhoenixAI")
st.markdown("### Agentic Legacy System DNA Extractor & Shadow Migration Platform")
if active_session:
    st.markdown(f"**Active Session:** `{active_session}`")
st.markdown("---")

# ════════════════════════════════════════════════════════════════════════════
# PIPELINE PHASE STATUS BAR
# ════════════════════════════════════════════════════════════════════════════
phases    = last_result.get("phases", {})
phase_map = {
    "dna_extraction":  "🧬 DNA Extraction",
    "replication":     "⚙️  Replication",
    "shadow_round_1":  "👁 Shadow Run 1",
    "self_healing":    "🔧 Self-Healing",
    "shadow_round_2":  "👁 Shadow Run 2",
    "cutover_advisory":"🚦 Cutover Advice",
}

cols = st.columns(len(phase_map))
for col, (key, label) in zip(cols, phase_map.items()):
    with col:
        if key in phases:
            st.markdown(f'<div class="phase-done">✅ {label}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="phase-wait">⬜ {label}</div>', unsafe_allow_html=True)

st.markdown("---")

# ════════════════════════════════════════════════════════════════════════════
# TABS
# ════════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🧬 DNA Database",
    "⚙️ Generated Code",
    "👁 Shadow Runs",
    "📈 Confidence Score",
    "🔧 Self-Healing Log",
    "🚦 Cutover Decision",
])

# ── TAB 1: DNA Database ───────────────────────────────────────────────────
with tab1:
    st.subheader("Business Rules DNA — Extracted from Legacy System")

    if search_btn and search_q:
        st.markdown(f"**Vector Search results for:** `{search_q}`")
        hits = search_similar_rules(search_q, limit=5)
        if hits:
            df_hits = pd.DataFrame(hits)[["rule_name", "category", "description", "quirk"]]
            st.dataframe(df_hits, use_container_width=True)
        else:
            st.info("No results (run pipeline first to populate DNA store).")
    elif active_session:
        rules = get_all_rules(active_session)
        if rules:
            df_rules = pd.DataFrame(rules)
            keep = [c for c in ["rule_id", "rule_name", "category", "description", "quirk"] if c in df_rules.columns]
            df_show = df_rules[keep].copy()
            df_show["quirk"] = df_show["quirk"].apply(lambda x: "⚠️ YES" if x else "No")

            quirk_rules  = df_show[df_show["quirk"] == "⚠️ YES"]
            normal_rules = df_show[df_show["quirk"] == "No"]

            st.markdown(f"**{len(rules)} rules extracted** — {len(quirk_rules)} legacy quirks detected")
            if not quirk_rules.empty:
                st.markdown("#### ⚠️ Legacy Quirks (non-standard behaviour)")
                st.dataframe(quirk_rules, use_container_width=True, hide_index=True)
            st.markdown("#### Standard Rules")
            st.dataframe(normal_rules, use_container_width=True, hide_index=True)
        else:
            st.info("Run the pipeline to populate DNA rules.")
    else:
        st.info("Run the pipeline first, then select a session.")

# ── TAB 2: Generated Code ─────────────────────────────────────────────────
with tab2:
    st.subheader("AI-Generated Modern Payroll Service")

    col_leg, col_mod = st.columns(2)

    with col_leg:
        st.markdown("#### 📜 Legacy System (PAYROLL-CALC v4.2)")
        legacy_src = Path(ROOT / "sample_legacy" / "legacy_payroll.py").read_text()
        st.code(legacy_src, language="python")

    with col_mod:
        st.markdown("#### ✨ Modern Service (AI-Generated)")
        modern_path = Path(ROOT / "services" / "modern_payroll.py")
        if modern_path.exists():
            modern_src = modern_path.read_text()
            st.code(modern_src, language="python")

            if active_session:
                db  = get_db()
                col_db = db[config.COLLECTIONS["generated_code"]]
                versions = list(col_db.find({"session_id": active_session}, {"_id": 0, "version": 1, "agent": 1, "generated_at": 1, "fixes": 1}).sort("version", 1))
                if versions:
                    st.markdown("#### Version History")
                    for v in versions:
                        fixes = v.get("fixes", [])
                        st.markdown(f"**v{v['version']}** — `{v['agent']}`")
                        for fix in fixes:
                            st.markdown(f"  - {fix}")
        else:
            st.info("Modern service not yet generated. Run the pipeline.")

# ── TAB 3: Shadow Runs ────────────────────────────────────────────────────
with tab3:
    st.subheader("Shadow Run — Legacy vs Modern Comparison")
    if active_session:
        shadow_col = get_collection("shadow_runs")
        docs = list(shadow_col.find(
            {"session_id": active_session},
            {"_id": 0, "employee_id": 1, "name": 1, "match": 1,
             "discrepancy_fields": 1, "healed": 1, "timestamp": 1}
        ).limit(100))

        if docs:
            total     = len(docs)
            matched   = sum(1 for d in docs if d["match"])
            mismatched = total - matched

            m1, m2, m3 = st.columns(3)
            m1.metric("Total Transactions", total)
            m2.metric("Matched ✅", matched)
            m3.metric("Mismatched ⚠️", mismatched)

            rows = []
            for d in docs:
                disc_str = ""
                for diff in d.get("discrepancy_fields", []):
                    disc_str += f"{diff['field']}: legacy={diff['legacy']:.2f} modern={diff['modern']:.2f} Δ={diff['delta']:.2f} | "
                rows.append({
                    "Employee": d.get("name", d["employee_id"]),
                    "Match":    "✅" if d["match"] else "❌",
                    "Healed":   "🔧 Yes" if d.get("healed") else ("—" if d["match"] else "No"),
                    "Discrepancies": disc_str.rstrip(" |") or "—",
                })

            df_shadow = pd.DataFrame(rows)
            st.dataframe(
                df_shadow.style.apply(
                    lambda row: ["background-color: #1a3a1a" if row["Match"] == "✅"
                                 else "background-color: #3a1a1a"] * len(row),
                    axis=1,
                ),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No shadow run data yet. Run the pipeline.")
    else:
        st.info("Run the pipeline first.")

# ── TAB 4: Confidence Score ───────────────────────────────────────────────
with tab4:
    st.subheader("Confidence Score — Live Match Rate Tracking")
    if active_session:
        history = get_confidence_history(active_session)
        if history:
            df_hist = pd.DataFrame(history)
            df_hist["timestamp"] = pd.to_datetime(df_hist["timestamp"])
            df_hist["match_pct"] = (df_hist["match_rate"] * 100).round(2)

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["timestamp"],
                y=df_hist["match_pct"],
                mode="lines+markers",
                name="Match Rate %",
                line=dict(color="#3fb950", width=3),
                marker=dict(size=10),
                fill="tozeroy",
                fillcolor="rgba(63,185,80,0.1)",
            ))
            fig.add_hline(
                y=99.9,
                line_dash="dash",
                line_color="#d29922",
                annotation_text="Cutover Threshold 99.9%",
                annotation_position="top left",
            )
            fig.update_layout(
                plot_bgcolor="#0e1117",
                paper_bgcolor="#0e1117",
                font_color="#c9d1d9",
                yaxis=dict(range=[0, 101], title="Match Rate %", gridcolor="#21262d"),
                xaxis=dict(title="Time", gridcolor="#21262d"),
                height=400,
            )
            st.plotly_chart(fig, use_container_width=True)

            latest = df_hist.iloc[-1]
            c1, c2, c3 = st.columns(3)
            c1.metric("Current Match Rate", f"{latest['match_pct']:.2f}%")
            c2.metric("Total Compared", int(df_hist["total_transactions"].sum()))
            c3.metric("Threshold", "99.9%")
        else:
            st.info("No confidence data yet. Run the pipeline.")
    else:
        st.info("Run the pipeline first.")

# ── TAB 5: Self-Healing Log ───────────────────────────────────────────────
with tab5:
    st.subheader("Self-Healing Agent — Fix Log")
    if active_session:
        audit_col = get_collection("audit")
        heal_docs = list(audit_col.find(
            {"session_id": active_session, "agent": "self_healing_agent"},
            {"_id": 0},
        ))
        mem_col = get_collection("memory")
        fix_mems = list(mem_col.find(
            {"session_id": active_session, "agent": "self_healing_agent"},
            {"_id": 0},
        ).sort("timestamp", 1))

        if fix_mems:
            for mem in fix_mems:
                st.markdown(f"🔧 {mem['content']}")
        elif heal_docs:
            for doc in heal_docs:
                for fix in doc.get("fixes", []):
                    st.markdown(f"🔧 {fix}")
        else:
            st.info("No self-healing actions yet. Will appear after pipeline run.")

        db  = get_db()
        col_db = db[config.COLLECTIONS["generated_code"]]
        heal_versions = list(col_db.find(
            {"session_id": active_session, "agent": "self_healing_agent"},
            {"_id": 0, "version": 1, "fixes": 1, "root_causes": 1, "generated_at": 1},
        ))
        if heal_versions:
            st.markdown("---")
            st.markdown("#### Root Causes Identified")
            for hv in heal_versions:
                for rc in hv.get("root_causes", []):
                    st.markdown(f"  🔍 {rc}")
    else:
        st.info("Run the pipeline first.")

# ── TAB 6: Cutover Decision ───────────────────────────────────────────────
with tab6:
    st.subheader("Cutover Advisory — Go / No-Go Decision")

    advice = phases.get("cutover_advisory", {})

    if advice:
        rec = advice.get("recommendation", "")
        badge_class = {"GO": "go-badge", "NOT_READY": "notready-badge"}.get(rec, "cond-badge")
        badge_icon  = {"GO": "🟢", "NOT_READY": "🔴"}.get(rec, "🟡")

        st.markdown(
            f'<div style="text-align:center; padding:20px">'
            f'<span class="{badge_class}">{badge_icon} {rec}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        conf_score = advice.get("confidence_score", 0)
        st.markdown(f"**Confidence Score:** {conf_score*100:.1f}%")
        st.markdown(f"**Reasoning:** {advice.get('reasoning', '')}")
        st.markdown("---")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### ⚠️ Risks")
            for r in advice.get("risks", []):
                st.markdown(f"- {r}")
        with c2:
            st.markdown("#### ✅ Next Steps")
            for s in advice.get("next_steps", []):
                st.markdown(f"- {s}")

        st.markdown("---")
        savings = advice.get("estimated_savings", {})
        if savings:
            st.markdown("#### 💰 Estimated Business Impact")
            s1, s2, s3 = st.columns(3)
            s1.metric("Time Saved", f"{savings.get('time_saved_months', '?')} months")
            s2.metric("Cost Saved", f"${savings.get('cost_saved_usd', 0):,.0f}")
            s3.metric("Risk Reduction", savings.get("risk_reduction", "—"))
    elif active_session:
        st.info("Pipeline complete — cutover advisory will appear here.")
    else:
        st.info("Run the pipeline first to get a cutover recommendation.")
