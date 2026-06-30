"""
NeuroTwin AI - Autonomous Enterprise Digital Twin Intelligence Platform.
Main Streamlit entry point. Manages application state, initializes agents,
orchestrates model training, and handles navigation.
"""

import streamlit as st
import pandas as pd
import os
import sys

# Configure Page Layout at the absolute top of the app
st.set_page_config(
    page_title="NeuroTwin AI - Digital Twin Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Append paths
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config.settings import DEFAULT_THRESHOLDS, MODEL_PARAMS
from utils.helpers import load_data, inject_custom_css
from agents.monitoring_agent import InfrastructureMonitoringAgent
from agents.prediction_agent import FailurePredictionAgent
from agents.rca_agent import RootCauseAnalysisAgent
from agents.recommendation_agent import RecommendationAgent
from agents.report_agent import ExecutiveReportAgent

# 1. State Initialization
if "df" not in st.session_state:
    st.session_state.df = load_data()

if "thresholds" not in st.session_state:
    st.session_state.thresholds = DEFAULT_THRESHOLDS.copy()

if "sensitivity" not in st.session_state:
    st.session_state.sensitivity = MODEL_PARAMS["sensitivity_default"]

# Instantiate agents dynamically with current thresholds
if "monitoring_agent" not in st.session_state:
    st.session_state.monitoring_agent = InfrastructureMonitoringAgent(st.session_state.thresholds)
else:
    st.session_state.monitoring_agent.thresholds = st.session_state.thresholds

if "rca_agent" not in st.session_state:
    st.session_state.rca_agent = RootCauseAnalysisAgent(st.session_state.thresholds)
else:
    st.session_state.rca_agent.thresholds = st.session_state.thresholds

if "prediction_agent" not in st.session_state:
    st.session_state.prediction_agent = FailurePredictionAgent()

if "recommendation_agent" not in st.session_state:
    st.session_state.recommendation_agent = RecommendationAgent()

if "report_agent" not in st.session_state:
    st.session_state.report_agent = ExecutiveReportAgent()

# 2. Automated Initial Model Training Check
# If the prediction model is not trained/loaded, train it silently on startup using the initial dataset.
if st.session_state.prediction_agent.model is None:
    with st.spinner("Initializing predictive failure modeling engine..."):
        st.session_state.prediction_agent.train(st.session_state.df)

# Inject custom dashboard stylesheet
inject_custom_css()

# 3. Streamlit Multi-Page Navigation Configuration
# Map separate script files under the pages/ directory
dashboard_page = st.Page("pages/dashboard_page.py", title="Dashboard", icon="📊", default=True)
monitoring_page = st.Page("pages/monitoring_page.py", title="Infrastructure Monitoring", icon="🖥️")
prediction_page = st.Page("pages/prediction_page.py", title="Failure Prediction", icon="🔮")
rca_page = st.Page("pages/rca_page.py", title="Root Cause Analysis", icon="🔍")
recommendation_page = st.Page("pages/recommendation_page.py", title="Recommendation Center", icon="💡")
reports_page = st.Page("pages/reports_page.py", title="Incident Reports", icon="📋")
analytics_page = st.Page("pages/analytics_page.py", title="Analytics", icon="📈")
settings_page = st.Page("pages/settings_page.py", title="System Settings", icon="⚙️")
about_page = st.Page("pages/about_page.py", title="About Project", icon="ℹ️")

# Build navigation sections to structure the sidebar professionally
pg = st.navigation({
    "Operations": [dashboard_page, monitoring_page],
    "Intelligence": [prediction_page, rca_page, recommendation_page],
    "Reporting & Analytics": [reports_page, analytics_page],
    "Management": [settings_page, about_page]
})

# Sidebar header branding
st.sidebar.markdown(
    """
    <div style='text-align: center; margin-bottom: 20px;'>
        <h2 style='margin-bottom: 0; color: #ffffff;'>NEUROTWIN AI</h2>
        <small style='color: #64748b; font-size: 0.75rem; letter-spacing: 0.05em;'>ENTERPRISE DIGITAL TWIN</small>
    </div>
    <hr style='border-color: #1f2937; margin-top: 0;'/>
    """,
    unsafe_allow_html=True
)

# Run page router
pg.run()

# Sidebar footer
st.sidebar.markdown(
    """
    <hr style='border-color: #1f2937; margin-bottom: 10px;'/>
    <div style='text-align: center;'>
        <span class='badge badge-active'>Offline Mode</span>
        <div style='color: #475569; font-size: 0.7rem; margin-top: 8px;'>v1.0.0 • Local ML Engine</div>
    </div>
    """,
    unsafe_allow_html=True
)
