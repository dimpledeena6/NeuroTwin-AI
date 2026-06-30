"""
NeuroTwin AI - Platform Analytics & Histology Page.
Computes long-term infrastructure health trends, resource utilization distributions (histograms),
service degradation metrics, and forecasting accuracy logs.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.helpers import PLOTLY_THEME_LAYOUT, make_pie_chart

# Page Header
st.markdown("<h1 style='margin-bottom: 5px;'>Infrastructure Analytics</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size: 1rem; margin-bottom: 25px;'>Long-term telemetry forensics, resource density analysis, and incident frequency profiling.</p>", unsafe_allow_html=True)

df = st.session_state.df.copy()
df["Timestamp_Parsed"] = pd.to_datetime(df["Timestamp"])
m_agent = st.session_state.monitoring_agent

# 1. Compute Historical System Health Trend
# We compute the health score over 20 temporal segments (bins) to show how it moves historically
df_sorted = df.sort_values("Timestamp_Parsed")
chunk_size = max(1, int(len(df_sorted)/20))

chunks = []

for i in range(0, len(df_sorted), chunk_size):
    chunks.append(df_sorted.iloc[i:i+chunk_size])

segment_times = []
segment_healths = []

for chunk in chunks:
    if len(chunk) == 0:
        continue
    seg_time = chunk["Timestamp_Parsed"].iloc[-1]
    seg_health = m_agent.calculate_system_health(chunk)
    segment_times.append(seg_time)
    segment_healths.append(seg_health)
    
health_trend_df = pd.DataFrame({
    "Timeline": segment_times,
    "System Health Score": segment_healths
})

# 2. Render System Health Trend Chart (Top Spot)
st.markdown("### Historical Health & Availability Index</h3>", unsafe_allow_html=True)
fig_trend = px.line(
    health_trend_df,
    x="Timeline",
    y="System Health Score",
    title="System Health Trend Over Monitored Window (SLA Target: 99.0%)",
    color_discrete_sequence=["#10b981"]
)
# Add threshold line at 90
fig_trend.add_hline(y=90.0, line_dash="dash", line_color="#ef4444", annotation_text="Critical SLA Boundary", annotation_position="top left")
fig_trend.update_layout(PLOTLY_THEME_LAYOUT)
st.plotly_chart(fig_trend, use_container_width=True)

st.markdown("<br/>", unsafe_allow_html=True)

# 3. Resource Utilisation Histograms (Grid layout)
st.markdown("### Resource Utilization Distribution Histograms</h3>", unsafe_allow_html=True)
col_an1, col_an2 = st.columns(2)

with col_an1:
    fig_cpu_hist = px.histogram(
        df,
        x="CPU Usage",
        color="Server Name",
        nbins=30,
        title="CPU Allocation Frequency Density (%)",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig_cpu_hist.update_layout(PLOTLY_THEME_LAYOUT)
    fig_cpu_hist.update_layout(barmode="overlay")
    fig_cpu_hist.update_traces(opacity=0.6)
    st.plotly_chart(fig_cpu_hist, use_container_width=True)
    
with col_an2:
    fig_mem_hist = px.histogram(
        df,
        x="Memory Usage",
        color="Server Name",
        nbins=30,
        title="Memory Allocation Frequency Density (%)",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig_mem_hist.update_layout(PLOTLY_THEME_LAYOUT)
    fig_mem_hist.update_layout(barmode="overlay")
    fig_mem_hist.update_traces(opacity=0.6)
    st.plotly_chart(fig_mem_hist, use_container_width=True)

st.markdown("<br/>", unsafe_allow_html=True)

# 4. Service Degradations & Errors Breakdown
col_err1, col_err2 = st.columns([1, 1])

with col_err1:
    st.markdown("### Microservice Incident Frequency</h3>", unsafe_allow_html=True)
    
    # Calculate sum of error counts per service
    service_errors = df.groupby("Service Name")["Error Count"].sum().reset_index()
    service_errors = service_errors.sort_values("Error Count", ascending=True)
    
    fig_svc_err = px.bar(
        service_errors,
        x="Error Count",
        y="Service Name",
        orientation="h",
        title="Aggregated Error Spikes by Microservice Group",
        color="Service Name",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig_svc_err.update_layout(PLOTLY_THEME_LAYOUT)
    fig_svc_err.update_layout(showlegend=False)
    st.plotly_chart(fig_svc_err, use_container_width=True)

with col_err2:
    st.markdown("### Alert Severity Distribution</h3>", unsafe_allow_html=True)
    
    severity_colors = {
        "Info": "#3b82f6",
        "Warning": "#f59e0b",
        "Critical": "#ef4444"
    }
    
    fig_sev_pie = make_pie_chart(
        df, 
        "Severity", 
        "Historical Alert Severity Allocation", 
        severity_colors
    )
    st.plotly_chart(fig_sev_pie, use_container_width=True)
