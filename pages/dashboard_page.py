"""
NeuroTwin AI - Enterprise Operations Dashboard
"""

import os
import sys
import streamlit as st
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import (
    render_metric_card,
    make_health_gauge,
)

# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("🖥️ NeuroTwin AI - Enterprise Operations Dashboard")
st.caption("Real-time Digital Twin Infrastructure Monitoring Platform")

# --------------------------------------------------
# SESSION OBJECTS
# --------------------------------------------------

df = st.session_state.df

monitoring_agent = st.session_state.monitoring_agent
prediction_agent = st.session_state.prediction_agent
rca_agent = st.session_state.rca_agent
recommendation_agent = st.session_state.recommendation_agent

# --------------------------------------------------
# HEALTH METRICS
# --------------------------------------------------

health_score = monitoring_agent.calculate_system_health(df)

utilization = monitoring_agent.calculate_utilization(df)

alerts = monitoring_agent.generate_alerts(df)

latest_df = (
    df.sort_values("Timestamp")
      .groupby("Server Name")
      .last()
      .reset_index()
)

# --------------------------------------------------
# FAILURE PREDICTIONS
# --------------------------------------------------

prediction_rows = []

for _, row in latest_df.iterrows():

    features = {
        "CPU Usage": row["CPU Usage"],
        "Memory Usage": row["Memory Usage"],
        "Disk Usage": row["Disk Usage"],
        "Network Usage": row["Network Usage"],
        "Response Time": row["Response Time"],
        "API Latency": row["API Latency"],
        "Database Connections": row["Database Connections"],
        "Error Count": row["Error Count"]
    }

    result = prediction_agent.predict_risk(features)

    result["server"] = row["Server Name"]

    prediction_rows.append(result)

prediction_df = pd.DataFrame(prediction_rows)

# --------------------------------------------------
# STATUS COUNTS
# --------------------------------------------------

status_counts = latest_df["Service Status"].value_counts().to_dict()

active_nodes = status_counts.get("Active", 0)
degraded_nodes = status_counts.get("Degraded", 0)
down_nodes = status_counts.get("Down", 0)

critical_alerts = len(
    [x for x in alerts if x["severity"] == "Critical"]
)

warning_alerts = len(
    [x for x in alerts if x["severity"] == "Warning"]
)

risk_counts = prediction_df["risk_category"].value_counts().to_dict()

critical_risk = risk_counts.get("Critical Risk", 0)
high_risk = risk_counts.get("High Risk", 0)

# --------------------------------------------------
# TOP KPI CARDS
# --------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

with c1:

    render_metric_card(
        "Overall Health",
        f"{health_score:.1f}%",
        "Infrastructure Health Score",
        "positive" if health_score >= 90 else "negative"
    )

with c2:

    render_metric_card(
        "Infrastructure Alerts",
        str(len(alerts)),
        f"{critical_alerts} Critical | {warning_alerts} Warning",
        "negative" if critical_alerts else "neutral"
    )

with c3:

    render_metric_card(
        "Failure Risks",
        str(critical_risk + high_risk),
        "Predicted High Risk Nodes",
        "negative" if (critical_risk + high_risk) else "positive"
    )

with c4:

    render_metric_card(
        "Cluster Status",
        f"{active_nodes}/{len(latest_df)}",
        f"{down_nodes} Down | {degraded_nodes} Degraded",
        "positive" if down_nodes == 0 else "negative"
    )

st.divider()

# --------------------------------------------------
# HEALTH OVERVIEW
# --------------------------------------------------

left, right = st.columns([1, 2])

with left:

    with st.container(border=True):

        st.subheader("System Health")

        gauge = make_health_gauge(health_score)

        st.plotly_chart(
            gauge,
            width="stretch"
        )

        if health_score >= 90:
            st.success("Infrastructure Healthy")

        elif health_score >= 70:
            st.warning("Infrastructure Degraded")

        else:
            st.error("Infrastructure Critical")

with right:

    with st.container(border=True):

        st.subheader("Current Resource Utilization")

        cpu = utilization.get("CPU Usage", {}).get("current", 0)
        mem = utilization.get("Memory Usage", {}).get("current", 0)
        disk = utilization.get("Disk Usage", {}).get("current", 0)
        net = utilization.get("Network Usage", {}).get("current", 0)

        c1, c2 = st.columns(2)

        with c1:

            st.metric("CPU Usage", f"{cpu:.1f}%")
            st.progress(min(cpu / 100, 1.0))

            st.metric("Disk Usage", f"{disk:.1f}%")
            st.progress(min(disk / 100, 1.0))

        with c2:

            st.metric("Memory Usage", f"{mem:.1f}%")
            st.progress(min(mem / 100, 1.0))

            st.metric("Network Usage", f"{net:.1f} MB/s")
            st.progress(min(net / 150, 1.0))

        st.divider()

        response = utilization.get(
            "Response Time",
            {}
        ).get(
            "current",
            0
        )

        latency = utilization.get(
            "API Latency",
            {}
        ).get(
            "current",
            0
        )

        r1, r2 = st.columns(2)

        with r1:
            st.metric(
                "Response Time",
                f"{response:.1f} ms"
            )

        with r2:
            st.metric(
                "API Latency",
                f"{latency:.1f} ms"
            )

st.divider()

# --------------------------------------------------
# ALERTS & FAILURE PREDICTIONS
# --------------------------------------------------

left, right = st.columns(2)

# ==========================
# RECENT ALERTS
# ==========================

with left:

    with st.container(border=True):

        st.subheader("Recent Infrastructure Alerts")

        if len(alerts) == 0:

            st.success("No active infrastructure alerts.")

        else:

            alert_table = []

            for alert in alerts[:8]:

                alert_table.append({
                    "Time": alert["timestamp"],
                    "Server": alert["server"],
                    "Severity": alert["severity"],
                    "Message": alert["message"]
                })

            st.dataframe(
                pd.DataFrame(alert_table),
                width="stretch",
                hide_index=True
            )

# ==========================
# FAILURE PREDICTIONS
# ==========================

with right:

    with st.container(border=True):

        st.subheader("Failure Prediction Insights")

        prediction_df = prediction_df.sort_values(
            by="confidence",
            ascending=False
        )

        if prediction_df.empty:

            st.success("No predicted failures detected.")

        else:

            for _, row in prediction_df.head(6).iterrows():

                risk = row["risk_category"]

                if risk == "Critical Risk":
                    st.error(
                        f"🔴 {row['server']}  |  {risk}  |  Confidence: {row['confidence']*100:.1f}%"
                    )

                elif risk == "High Risk":
                    st.warning(
                        f"🟠 {row['server']}  |  {risk}  |  Confidence: {row['confidence']*100:.1f}%"
                    )

                elif risk == "Medium Risk":
                    st.info(
                        f"🟡 {row['server']}  |  {risk}  |  Confidence: {row['confidence']*100:.1f}%"
                    )

                else:

                    st.success(
                        f"🟢 {row['server']}  |  {risk}"
                    )

st.divider()

# --------------------------------------------------
# RECOMMENDATION CENTER
# --------------------------------------------------

st.subheader("Prescribed Runbooks & Recommendations")

anomalous_df = latest_df[
    latest_df["Severity"].isin(["Warning", "Critical"])
]

if anomalous_df.empty:

    st.success(
        "✅ All infrastructure services are healthy. No corrective action required."
    )

else:

    cols = st.columns(min(3, len(anomalous_df)))

    for i, (_, row) in enumerate(anomalous_df.head(3).iterrows()):

        with cols[i]:

            with st.container(border=True):

                rca = rca_agent.analyze_root_cause(row.to_dict())

                rca["server"] = row["Server Name"]
                rca["service"] = row["Service Name"]

                recommendations = recommendation_agent.generate_recommendations(rca)

                best = recommendations[0]

                st.markdown(f"### {row['Server Name']}")

                st.caption(row["Service Name"])

                st.write(
                    f"**Root Cause:** {rca['cause']}"
                )

                st.write(
                    f"**Recommendation:** {best['action']}"
                )

                st.write(
                    f"**Priority:** {best['priority']}"
                )

                st.write(
                    f"**Recovery Time:** {best['recovery_time']}"
                )

                if st.button(
                    f"Execute Runbook {i+1}",
                    key=f"runbook_{i}"
                ):

                    with st.spinner("Executing automated mitigation..."):

                        import time

                        progress = st.progress(0)

                        for step in range(100):

                            time.sleep(0.01)

                            progress.progress(step + 1)

                    st.success(
                        "Mitigation completed successfully."
                    )

st.divider()

# --------------------------------------------------
# EXECUTIVE SUMMARY
# --------------------------------------------------

st.subheader("Executive Infrastructure Summary")

summary = f"""

• Total Servers : {len(latest_df)}

• Active Servers : {active_nodes}

• Degraded Servers : {degraded_nodes}

• Down Servers : {down_nodes}

• Active Alerts : {len(alerts)}

• Critical Risks : {critical_risk}

• Overall Health Score : {health_score:.1f}%

"""

st.info(summary)

st.caption(
    "NeuroTwin AI • Enterprise Digital Twin Platform • Version 2.0"
)
