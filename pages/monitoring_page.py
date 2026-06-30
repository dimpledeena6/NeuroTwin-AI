"""
NeuroTwin AI - Infrastructure Monitoring Page.
Provides interactive filtering of multi-variate telemetry streams, and renders
observability charts (CPU, memory, disk, network, latency, connections, and error counts).
Includes anomaly highlights and server-specific comparisons.
"""

import streamlit as st
import pandas as pd
import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.helpers import (
    make_metrics_line_chart, 
    make_anomaly_scatter_chart, 
    make_horizontal_bar
)

# Page Header
st.markdown("<h1 style='margin-bottom: 5px;'>Infrastructure Monitoring</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size: 1rem; margin-bottom: 25px;'>Granular metrics visualization, resource utilization charts, and statistical outlier identification.</p>", unsafe_allow_html=True)

# Fetch data
df = st.session_state.df.copy()
# Ensure Timestamp is datetime
df["Timestamp_Parsed"] = pd.to_datetime(df["Timestamp"])

# 1. Filter Control Panel (Collapsible or Expandable Card)
with st.expander("🔍 Advanced Telemetry Filtering Controls", expanded=True):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        all_servers = sorted(df["Server Name"].unique())
        selected_servers = st.multiselect(
            "Filter by Host / Server Name", 
            options=all_servers, 
            default=all_servers[:4],
            help="Select the servers to display telemetry line charts for."
        )
        
    with col2:
        all_services = sorted(df["Service Name"].unique())
        selected_services = st.multiselect(
            "Filter by Microservice Name", 
            options=all_services, 
            default=all_services,
            help="Select the services to show metrics for."
        )
        
    with col3:
        all_severities = sorted(df["Severity"].unique())
        selected_severities = st.multiselect(
            "Filter by Metric Alert Severity", 
            options=all_severities, 
            default=all_severities,
            help="Filter logs and events by severity."
        )
        
    # Date slider
    min_date = df["Timestamp_Parsed"].min().to_pydatetime()
    max_date = df["Timestamp_Parsed"].max().to_pydatetime()
    
    start_time, end_time = st.slider(
        "Select Monitoring Timeline Range",
        min_value=min_date,
        max_value=max_date,
        value=(min_date, max_date),
        format="MM/DD HH:mm",
        help="Drag to view a specific time period."
    )

# Apply filters
filtered_df = df[
    (df["Server Name"].isin(selected_servers)) &
    (df["Service Name"].isin(selected_services)) &
    (df["Severity"].isin(selected_severities)) &
    (df["Timestamp_Parsed"] >= start_time) &
    (df["Timestamp_Parsed"] <= end_time)
]

if filtered_df.empty:
    st.warning("No telemetry records match the selected filters. Please adjust the settings.")
else:
    # 2. Tabs categorization (Datadog style)
    tab_sys, tab_app, tab_db, tab_anom = st.tabs([
        "🖥️ Compute & Storage Resources", 
        "⚡ Application Metrics", 
        "🗄️ Database & Middleware", 
        "🚨 Statistical Anomalies"
    ])
    
    with tab_sys:
        st.markdown("### Compute Resource Trends")
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            fig_cpu = make_metrics_line_chart(filtered_df, "CPU Usage", "CPU Utilization trend (%)")
            st.plotly_chart(fig_cpu, use_container_width=True)
        with col_c2:
            fig_mem = make_metrics_line_chart(filtered_df, "Memory Usage", "Memory Allocation trend (%)")
            st.plotly_chart(fig_mem, use_container_width=True)
            
        st.markdown("### Disk Space Storage Status")
        fig_disk = make_metrics_line_chart(filtered_df, "Disk Usage", "Disk Partition Consumption (%)")
        st.plotly_chart(fig_disk, use_container_width=True)
        
    with tab_app:
        st.markdown("### Latency & Response Speeds")
        col_rt1, col_rt2 = st.columns(2)
        with col_rt1:
            fig_rt = make_metrics_line_chart(filtered_df, "Response Time", "HTTP Response Time (ms)")
            st.plotly_chart(fig_rt, use_container_width=True)
        with col_rt2:
            fig_lat = make_metrics_line_chart(filtered_df, "API Latency", "Internal API Latency (ms)")
            st.plotly_chart(fig_lat, use_container_width=True)
            
        st.markdown("### Error Incidents")
        col_err1, col_err2 = st.columns([2, 1])
        with col_err1:
            fig_err = make_metrics_line_chart(filtered_df, "Error Count", "Error frequency rate (counts/min)")
            st.plotly_chart(fig_err, use_container_width=True)
        with col_err2:
            # Show high error counts in a simple summary chart
            top_errors = filtered_df.groupby("Server Name")["Error Count"].sum().reset_index()
            fig_err_bar = make_horizontal_bar(top_errors, "Error Count", "Server Name", "Aggregated Errors by Host")
            st.plotly_chart(fig_err_bar, use_container_width=True)
            
    with tab_db:
        st.markdown("### Database Connection Pools & Ingress Network")
        col_db1, col_db2 = st.columns(2)
        with col_db1:
            fig_db = make_metrics_line_chart(filtered_df, "Database Connections", "Active Database Client Connections")
            st.plotly_chart(fig_db, use_container_width=True)
        with col_db2:
            fig_net = make_metrics_line_chart(filtered_df, "Network Usage", "Network Throughput Volume (MB/s)")
            st.plotly_chart(fig_net, use_container_width=True)
            
    with tab_anom:
        st.markdown("### Statistical Outlier Tracking")
        st.markdown("<p style='color:#94a3b8;'>Applying rolling standard deviation (Z-score > 2.5) analysis on response latency. Outliers point to systematic stress nodes.</p>", unsafe_allow_html=True)
        
        # Calculate anomalies using the Monitoring Agent
        mon_agent = st.session_state.monitoring_agent
        anom_df = mon_agent.detect_anomalies(filtered_df)
        
        # Render Chart
        fig_anom = make_anomaly_scatter_chart(anom_df, "Detected Outliers on Response Latency")
        st.plotly_chart(fig_anom, use_container_width=True)
        
        # Render a quick summary of anomalies
        anomaly_only = anom_df[anom_df["Is Anomaly"]].sort_values("Timestamp", ascending=False)
        if anomaly_only.empty:
            st.success("No anomalies detected in the current filtered scope. Cluster metrics are statistically stable.")
        else:
            st.warning(f"Detected {len(anomaly_only)} statistical anomalies. Review log events below:")
            st.dataframe(
                anomaly_only[[
                    "Timestamp", "Server Name", "Service Name", "Response Time", "API Latency", "Error Count", "Severity"
                ]].head(15),
                use_container_width=True
            )
