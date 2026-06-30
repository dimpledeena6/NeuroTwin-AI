"""
NeuroTwin AI - Root Cause Analysis
"""

import streamlit as st
import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.title("🔍 Root Cause Analysis (RCA)")
st.caption(
    "AI-powered infrastructure diagnostics and intelligent failure investigation."
)

df = st.session_state.df
rca_agent = st.session_state.rca_agent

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

report = rca_agent.analyze_root_cause(server.to_dict())

st.divider()

left, right = st.columns([1,2])

with left:

    with st.container(border=True):

        st.subheader("Telemetry Indicators")

        st.metric(
            "Environment",
            server["Environment"]
        )

        st.metric(
            "Microservice",
            server["Service Name"]
        )

        st.metric(
            "Status",
            server["Service Status"]
        )

        st.metric(
            "CPU Usage",
            f"{server['CPU Usage']:.1f}%"
        )

        st.metric(
            "Memory Usage",
            f"{server['Memory Usage']:.1f}%"
        )

        st.metric(
            "Disk Usage",
            f"{server['Disk Usage']:.1f}%"
        )

        st.metric(
            "Response Time",
            f"{server['Response Time']:.1f} ms"
        )
with right:

    with st.container(border=True):

        st.subheader("Diagnostic Assessment")

        severity = report.get("severity", "Info")
        cause = report.get("cause", "Normal Operation")
        summary = report.get(
            "summary",
            "All infrastructure metrics are operating within normal limits."
        )

        if severity == "Critical":
            st.error(f"🔴 {cause}")

        elif severity == "Warning":
            st.warning(f"🟠 {cause}")

        else:
            st.success(f"🟢 {cause}")

        st.write(summary)

        st.divider()

        confidence = report.get("confidence", 95)

        st.markdown("### Diagnostic Confidence")

        st.progress(confidence / 100)

        st.metric(
            "Confidence Score",
            f"{confidence:.1f}%"
        )

        st.divider()

        st.markdown("### Root Cause")

        st.info(cause)

        impact = report.get(
            "business_impact",
            "No significant business impact detected."
        )

        st.markdown("### Business Impact")

        st.write(impact)

st.divider()

# -------------------------------------------------------
# RECOMMENDED ACTIONS
# -------------------------------------------------------

st.subheader("🛠 Recommended Recovery Actions")

recommendations = report.get("recommendations", [])

if recommendations:

    for rec in recommendations:

        st.success(f"✅ {rec}")

else:

    st.info("No corrective action required. Infrastructure is healthy.")

st.divider()

# -------------------------------------------------------
# METRIC SUMMARY
# -------------------------------------------------------

st.subheader("Infrastructure Metric Summary")

metric_df = pd.DataFrame({

    "Metric": [
        "CPU Usage",
        "Memory Usage",
        "Disk Usage",
        "Response Time",
        "API Latency",
        "Database Connections",
        "Error Count"
    ],

    "Value": [

        server["CPU Usage"],
        server["Memory Usage"],
        server["Disk Usage"],
        server["Response Time"],
        server["API Latency"],
        server["Database Connections"],
        server["Error Count"]

    ]

})

st.dataframe(
    metric_df,
    width="stretch",
    hide_index=True
)

st.divider()

st.success("✅ Root Cause Analysis Completed Successfully")

st.caption(
    "NeuroTwin AI Enterprise Platform • RCA Engine v2.0"
)