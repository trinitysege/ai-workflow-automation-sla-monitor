from __future__ import annotations
import pandas as pd
import streamlit as st
from automation_engine import load_sample_data, process_tickets, validate_ticket_frame

st.set_page_config(page_title="Workflow Automation & SLA Monitor", page_icon="⚙️", layout="wide")
st.title("Workflow Automation & SLA Monitor")
st.caption("Validate → prioritise → route → check SLA → create an audit trail.")
with st.sidebar:
    st.header("Input")
    uploaded = st.file_uploader("Upload a ticket CSV", type=["csv"])
    use_sample = st.checkbox("Use included sample dataset", value=uploaded is None)
    st.caption("Transparent rules only; no external ticketing system is connected.")
try:
    if uploaded is not None:
        source, source_label = pd.read_csv(uploaded), uploaded.name
    elif use_sample:
        source, source_label = load_sample_data(), "Included synthetic dataset"
    else:
        st.info("Upload a CSV or select the sample dataset."); st.stop()
except Exception as exc:
    st.error(f"Could not read input: {exc}"); st.stop()
st.subheader("1. Input validation")
errors = validate_ticket_frame(source)
if errors:
    for error in errors: st.error(error)
    st.stop()
st.success(f"{len(source):,} records passed validation. Source: {source_label}.")
if st.button("Run automation workflow", type="primary", use_container_width=True):
    try: st.session_state["result"] = process_tickets(source)
    except Exception as exc: st.error(f"Workflow failed: {exc}")
result = st.session_state.get("result")
if result is None:
    st.info("Run the workflow to generate priorities, assignments, SLA flags and audit records.")
    st.stop()
st.subheader("2. Workflow results")
open_rows = result[result["status"].astype(str).str.lower() != "closed"]
cols = st.columns(4)
cols[0].metric("Tickets processed", f"{len(result):,}")
cols[1].metric("SLA breached", int((open_rows.sla_status == "Breached").sum()))
cols[2].metric("At risk", int((open_rows.sla_status == "At risk").sum()))
cols[3].metric("Human review", int(result.requires_human_review.sum()))
a,b = st.columns(2)
with a:
    st.markdown("**Priority distribution**")
    st.bar_chart(result.priority.value_counts().reindex(["Urgent","High","Medium","Low"],fill_value=0))
with b:
    st.markdown("**Open-ticket SLA status**")
    st.bar_chart(open_rows.sla_status.value_counts().reindex(["Breached","At risk","On track"],fill_value=0))
st.subheader("3. Review queue")
only_review = st.checkbox("Show human-review items only")
st.dataframe(result[result.requires_human_review] if only_review else result, use_container_width=True, hide_index=True)
summary = result.groupby(["assigned_team","priority","sla_status"],dropna=False).size().rename("ticket_count").reset_index()
st.subheader("4. Audit and export")
st.dataframe(summary,use_container_width=True,hide_index=True)
st.download_button("Download full workflow audit",result.to_csv(index=False).encode(), "workflow_audit.csv","text/csv")
st.download_button("Download queue summary",summary.to_csv(index=False).encode(),"queue_summary.csv","text/csv")
st.caption("Recommendations only. A human operator must approve sensitive cases and real-world actions.")
