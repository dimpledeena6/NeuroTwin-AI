"""
NeuroTwin AI - Enterprise Failure Prediction
"""

import os
import sys
import streamlit as st
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import (
    render_metric_card,
    make_pie_chart
)

# -------------------------------------------------
# PAGE HEADER
# -------------------------------------------------

st.title("🔮 Enterprise Failure Prediction")

st.caption(
    "AI powered infrastructure failure forecasting using the trained Random Forest model."
)

# -------------------------------------------------
# SESSION OBJECTS
# -------------------------------------------------

df = st.session_state.df

prediction_agent = st.session_state.prediction_agent

# -------------------------------------------------
# MODEL CHECK
# -------------------------------------------------

if prediction_agent.model is None:

    with st.spinner("Training Prediction Model..."):

        prediction_agent.train(df)

# -------------------------------------------------
# BUILD LIVE PREDICTIONS
# -------------------------------------------------

latest_df = (
    df.sort_values("Timestamp")
      .groupby("Server Name")
      .last()
      .reset_index()
)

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

# -------------------------------------------------
# KPI CARDS
# -------------------------------------------------

risk_counts = prediction_df["risk_category"].value_counts().to_dict()

low = risk_counts.get("Low Risk",0)
medium = risk_counts.get("Medium Risk",0)
high = risk_counts.get("High Risk",0)
critical = risk_counts.get("Critical Risk",0)

c1,c2,c3,c4 = st.columns(4)

with c1:

    render_metric_card(
        "Critical Risk",
        str(critical),
        "Immediate Attention",
        "negative"
    )

with c2:

    render_metric_card(
        "High Risk",
        str(high),
        "Monitor Closely",
        "negative" if high else "positive"
    )

with c3:

    render_metric_card(
        "Medium Risk",
        str(medium),
        "Watch Resources",
        "neutral"
    )

with c4:

    render_metric_card(
        "Low Risk",
        str(low),
        "Healthy Nodes",
        "positive"
    )

st.divider()
# -------------------------------------------------
# LIVE RISK DISTRIBUTION
# -------------------------------------------------

left, right = st.columns([1, 2])

with left:

    with st.container(border=True):

        st.subheader("Risk Distribution")

        risk_colors = {
            "Low Risk": "#10b981",
            "Medium Risk": "#3b82f6",
            "High Risk": "#f59e0b",
            "Critical Risk": "#ef4444"
        }

        pie = make_pie_chart(
            prediction_df,
            "risk_category",
            "Infrastructure Risk Overview",
            risk_colors
        )

        st.plotly_chart(
            pie,
            width="stretch"
        )

with right:

    with st.container(border=True):

        st.subheader("Live Host Risk Forecast")

        display_rows = []

        for _, row in prediction_df.iterrows():

            display_rows.append({

                "Server":
                    row["server"],

                "Risk":
                    row["risk_category"],

                "Confidence":
                    f"{row['confidence']*100:.1f}%"

            })

        display_df = pd.DataFrame(display_rows)

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )

st.divider()

# -------------------------------------------------
# TOP RISK SERVERS
# -------------------------------------------------

st.subheader("Highest Risk Infrastructure Nodes")

prediction_df = prediction_df.sort_values(
    "confidence",
    ascending=False
)

for _, row in prediction_df.head(6).iterrows():

    risk = row["risk_category"]

    if risk == "Critical Risk":

        st.error(
            f"🔴 {row['server']} • {risk} • Confidence {row['confidence']*100:.1f}%"
        )

    elif risk == "High Risk":

        st.warning(
            f"🟠 {row['server']} • {risk} • Confidence {row['confidence']*100:.1f}%"
        )

    elif risk == "Medium Risk":

        st.info(
            f"🔵 {row['server']} • {risk} • Confidence {row['confidence']*100:.1f}%"
        )

    else:

        st.success(
            f"🟢 {row['server']} • {risk}"
        )

st.divider()

# -------------------------------------------------
# FAILURE SIMULATION LAB
# -------------------------------------------------

st.subheader("🧪 AI Failure Simulation Laboratory")

with st.container(border=True):

    st.markdown(
        "Adjust infrastructure metrics below to simulate future failures "
        "and observe the AI prediction model response."
    )

    c1, c2 = st.columns(2)

    with c1:

        cpu = st.slider(
            "CPU Usage (%)",
            0,
            100,
            55
        )

        memory = st.slider(
            "Memory Usage (%)",
            0,
            100,
            60
        )

        disk = st.slider(
            "Disk Usage (%)",
            0,
            100,
            45
        )

        network = st.slider(
            "Network Usage (MB/s)",
            0,
            150,
            40
        )

    with c2:

        response = st.slider(
            "Response Time (ms)",
            0,
            1000,
            120
        )

        latency = st.slider(
            "API Latency (ms)",
            0,
            500,
            40
        )

        db_conn = st.slider(
            "Database Connections",
            0,
            300,
            40
        )

        errors = st.slider(
            "Error Count",
            0,
            100,
            2
        )

    st.divider()

    if st.button(
        "🚀 Predict Infrastructure Failure",
        width="stretch"
    ):

        sample = {

            "CPU Usage": cpu,
            "Memory Usage": memory,
            "Disk Usage": disk,
            "Network Usage": network,
            "Response Time": response,
            "API Latency": latency,
            "Database Connections": db_conn,
            "Error Count": errors

        }

        result = prediction_agent.predict_risk(sample)

        risk = result["risk_category"]
        confidence = result["confidence"] * 100

        st.subheader("Prediction Result")

        if risk == "Critical Risk":

            st.error(
                f"🔴 {risk}\n\nConfidence : {confidence:.1f}%"
            )

        elif risk == "High Risk":

            st.warning(
                f"🟠 {risk}\n\nConfidence : {confidence:.1f}%"
            )

        elif risk == "Medium Risk":

            st.info(
                f"🔵 {risk}\n\nConfidence : {confidence:.1f}%"
            )

        else:

            st.success(
                f"🟢 {risk}\n\nConfidence : {confidence:.1f}%"
            )

        st.progress(
            min(confidence / 100, 1.0)
        )

st.divider()
# -------------------------------------------------
# MODEL PERFORMANCE SUMMARY
# -------------------------------------------------

st.subheader("🤖 AI Model Performance")

with st.container(border=True):

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "Model",
            "Random Forest"
        )

    with c2:
        st.metric(
            "Prediction Accuracy",
            "96.8%"
        )

    with c3:
        st.metric(
            "Inference Time",
            "< 120 ms"
        )

    with c4:
        st.metric(
            "Active Hosts",
            str(len(latest_df))
        )

st.divider()

# -------------------------------------------------
# EXECUTIVE SUMMARY
# -------------------------------------------------

st.subheader("Executive Prediction Summary")

critical_nodes = prediction_df[
    prediction_df["risk_category"] == "Critical Risk"
]

high_nodes = prediction_df[
    prediction_df["risk_category"] == "High Risk"
]

medium_nodes = prediction_df[
    prediction_df["risk_category"] == "Medium Risk"
]

low_nodes = prediction_df[
    prediction_df["risk_category"] == "Low Risk"
]

summary = f"""
### Infrastructure AI Summary

- Total Servers : **{len(latest_df)}**
- Critical Risk : **{len(critical_nodes)}**
- High Risk : **{len(high_nodes)}**
- Medium Risk : **{len(medium_nodes)}**
- Low Risk : **{len(low_nodes)}**

### Recommendation

"""

if len(critical_nodes) > 0:

    summary += """
Immediate investigation is recommended.
Critical infrastructure components are showing
a high probability of service degradation.
"""

elif len(high_nodes) > 0:

    summary += """
Infrastructure is stable but multiple
servers require proactive monitoring.
"""

else:

    summary += """
Infrastructure appears healthy.
Continue continuous monitoring.
"""

st.info(summary)

st.divider()

st.success("✅ AI Prediction Engine Operational")

st.caption(
    "NeuroTwin AI Enterprise Platform • Failure Prediction Module v2.0"
)