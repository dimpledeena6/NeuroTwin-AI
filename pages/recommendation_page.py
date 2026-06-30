"""
NeuroTwin AI - Recommendation Center
"""

import streamlit as st
import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.title("💡 Recommendation & Mitigation Center")
st.caption(
    "AI-generated remediation plans and operational runbooks."
)

df = st.session_state.df
rca_agent = st.session_state.rca_agent
rec_agent = st.session_state.recommendation_agent

latest_df = (
    df.sort_values("Timestamp")
      .groupby("Server Name")
      .last()
      .reset_index()
)

servers = latest_df["Server Name"].tolist()

selected_server = st.selectbox(
    "Select Infrastructure Host",
    servers
)

server = latest_df[
    latest_df["Server Name"] == selected_server
].iloc[0]

rca_report = rca_agent.analyze_root_cause(server.to_dict())

recommendations = rec_agent.generate_recommendations(rca_report)

st.divider()

if server["Severity"] == "Critical":
    st.error("🔴 Critical infrastructure issue detected.")

elif server["Severity"] == "Warning":
    st.warning("🟠 Warning detected. Preventive action recommended.")

else:
    st.success("🟢 No active issues. Displaying preventive best practices.")

st.subheader(
    f"Recommendations for {server['Server Name']}"
)
st.divider()

st.subheader("🛠 AI Recommended Actions")

if recommendations:

    for i, rec in enumerate(recommendations, start=1):

        priority = rec.get("priority", "Medium")

        if priority == "Critical":
            st.error(f"### {i}. {rec['action']}")

        elif priority == "High":
            st.warning(f"### {i}. {rec['action']}")

        else:
            st.info(f"### {i}. {rec['action']}")

        c1, c2 = st.columns(2)

        with c1:
            st.metric(
                "Priority",
                priority
            )

            st.metric(
                "Recovery Time",
                rec.get("recovery_time", "N/A")
            )

        with c2:
            st.metric(
                "Business Impact",
                rec.get("business_impact", "N/A")
            )

            st.metric(
                "Automation",
                "Supported"
            )

        st.write("**Description**")

        st.write(
            rec.get(
                "description",
                "Follow the recommended operational procedure."
            )
        )

        st.divider()

else:

    st.success(
        "No corrective actions required. Infrastructure is healthy."
    )
st.divider()

# -------------------------------------------------------
# RUNBOOK
# -------------------------------------------------------

st.subheader("📋 Operational Runbook")

if recommendations:

    for i, rec in enumerate(recommendations, start=1):

        with st.expander(
            f"Runbook {i} • {rec['action']}",
            expanded=(i == 1)
        ):

            st.markdown("### Execution Steps")

            steps = rec.get(
                "steps",
                [
                    "Validate infrastructure health.",
                    "Execute remediation.",
                    "Verify service recovery.",
                    "Monitor for 15 minutes.",
                    "Close incident."
                ]
            )

            for step_no, step in enumerate(steps, start=1):
                st.write(f"**Step {step_no}:** {step}")

st.divider()

# -------------------------------------------------------
# EXECUTIVE SUMMARY
# -------------------------------------------------------

st.subheader("📊 Executive Summary")

critical = sum(
    1 for r in recommendations
    if r.get("priority") == "Critical"
)

high = sum(
    1 for r in recommendations
    if r.get("priority") == "High"
)

medium = sum(
    1 for r in recommendations
    if r.get("priority") == "Medium"
)

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Critical Actions", critical)

with c2:
    st.metric("High Priority", high)

with c3:
    st.metric("Medium Priority", medium)

st.divider()

st.success("✅ Recommendation Engine Completed Successfully")

st.caption(
    "NeuroTwin AI Enterprise Platform • Recommendation Engine v2.0"
)
