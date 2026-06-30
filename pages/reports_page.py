"""
NeuroTwin AI - Incident Reports Portal.
Compiles real-time metrics, active alerts, ML model predictions, RCA diagnostic logic, 
and recommendations into an executive summary. Provides downloadable Markdown and Plain Text file builders.
"""

import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Page Header
st.markdown("<h1 style='margin-bottom: 5px;'>Executive Incident Reports</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size: 1rem; margin-bottom: 25px;'>Compile and download executive-ready diagnostic summaries, timelines, and action runbooks.</p>", unsafe_allow_html=True)

df = st.session_state.df
m_agent = st.session_state.monitoring_agent
p_agent = st.session_state.prediction_agent
rca_agent = st.session_state.rca_agent
rec_agent = st.session_state.recommendation_agent
rep_agent = st.session_state.report_agent

# 1. Report Scope Config
st.markdown("<div style='background-color:#161920; padding:20px; border-radius:12px; border:1px solid #232936; margin-bottom: 25px;'>", unsafe_allow_html=True)
st.markdown("<h4>Report Scope & Formatting Settings</h4>", unsafe_allow_html=True)

col_sc1, col_sc2 = st.columns(2)
with col_sc1:
    report_scope = st.selectbox(
        "Select Report Target Scope",
        options=["Global Platform Brief", "Anomalous Nodes Only", "Production Clusters Only"],
        help="Filter which servers are included in the generated report."
    )
with col_sc2:
    confidential_flag = st.checkbox("Include Enterprise Confidentiality Header", value=True)
    
st.markdown("</div>", unsafe_allow_html=True)

# 2. Gather Report Data based on settings
latest_df = df.sort_values("Timestamp").groupby("Server Name").last().reset_index()

# Filter target servers
if report_scope == "Anomalous Nodes Only":
    target_df = latest_df[latest_df["Severity"].isin(["Warning", "Critical"])]
elif report_scope == "Production Clusters Only":
    target_df = latest_df[latest_df["Environment"] == "Production"]
else:
    target_df = latest_df

# Check if target empty
if target_df.empty:
    st.info("No servers match the report scope criteria. Resetting to full global scope.")
    target_df = latest_df

# Fetch System Health Index for target servers
system_health = m_agent.calculate_system_health(target_df)

# Fetch utilization averages
util = m_agent.calculate_utilization(target_df)

# Fetch Alerts for target servers
all_alerts = m_agent.generate_alerts(df) # full history alerts for recent state
target_servers_list = target_df["Server Name"].tolist()
active_alerts = [a for a in all_alerts if a["server"] in target_servers_list]

# Fetch predictions
predictions = []
for _, row in target_df.iterrows():
    feat = {
        "CPU Usage": row["CPU Usage"],
        "Memory Usage": row["Memory Usage"],
        "Disk Usage": row["Disk Usage"],
        "Network Usage": row["Network Usage"],
        "Response Time": row["Response Time"],
        "API Latency": row["API Latency"],
        "Database Connections": row["Database Connections"],
        "Error Count": row["Error Count"]
    }
    pred_res = p_agent.predict_risk(feat)
    pred_res["server"] = row["Server Name"]
    pred_res["primary_metric"] = "Memory" if row["Memory Usage"] > 80 else ("CPU" if row["CPU Usage"] > 80 else "Response Time")
    predictions.append(pred_res)

# Fetch RCA report details
rca_reports = []
recommendations = []
for _, row in target_df.iterrows():
    # Only run RCA on servers with elevated metrics for clean report presentation
    if row["Severity"] in ["Warning", "Critical"]:
        rca = rca_agent.analyze_root_cause(row.to_dict())
        rca["server"] = row["Server Name"]
        rca["service"] = row["Service Name"]
        rca_reports.append(rca)
        
        # Get recommendations
        recs = rec_agent.generate_recommendations(rca)
        for r in recs:
            r["server"] = row["Server Name"]
            recommendations.append(r)

# Generate reports
markdown_report = rep_agent.generate_markdown_report(
    system_health, util, active_alerts, predictions, rca_reports, recommendations
)
plaintext_report = rep_agent.generate_plaintext_report(
    system_health, util, active_alerts, predictions, rca_reports, recommendations
)

# Confidential header addition
if confidential_flag:
    conf_header = "========================================================================\n"
    conf_header += "PROPRIETARY AND CONFIDENTIAL - STRICTLY FOR ENTERPRISE INTERNAL REVIEW\n"
    conf_header += "========================================================================\n\n"
    plaintext_report = conf_header + plaintext_report
    
    conf_header_md = "> [!IMPORTANT]\n> **PROPRIETARY AND CONFIDENTIAL** • *This digital twin diagnostic report contains sensitive telemetry insights and SRE runbook procedures. Distribution is strictly limited to authorized SRE, DevOps, and Technology Management personnel.*\n\n"
    markdown_report = conf_header_md + markdown_report

# 3. Download Buttons
col_dl1, col_dl2 = st.columns(2)
with col_dl1:
    st.download_button(
        label="📥 Download Markdown Report (.md)",
        data=markdown_report,
        file_name=f"neurotwin_incident_report_{report_scope.lower().replace(' ', '_')}.md",
        mime="text/markdown",
        use_container_width=True
    )
with col_dl2:
    st.download_button(
        label="📥 Download Plain Text Brief (.txt)",
        data=plaintext_report,
        file_name=f"neurotwin_incident_report_{report_scope.lower().replace(' ', '_')}.txt",
        mime="text/plain",
        use_container_width=True
    )

st.markdown("<br/>", unsafe_allow_html=True)

# 4. Interactive Report Preview (in styled code block or markdown expander)
st.markdown("### Executive Report Interactive Preview")
st.markdown("<div style='background-color:#161920; padding:25px; border-radius:12px; border:1px solid #232936; max-height: 600px; overflow-y: auto;'>", unsafe_allow_html=True)
st.markdown(markdown_report)
st.markdown("</div>", unsafe_allow_html=True)
