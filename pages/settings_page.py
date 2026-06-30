"""
NeuroTwin AI - System Settings Page.
Allows modifying thresholds for anomalies, adjusting ML prediction sensitivity,
configuring alert targets, and triggering data generation resets.
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DEFAULT_THRESHOLDS, MODEL_PARAMS
from utils.helpers import reset_dataset

# Page Header
st.markdown("<h1 style='margin-bottom: 5px;'>System Settings</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size: 1rem; margin-bottom: 25px;'>Adjust operational thresholds, calibrate ML risk sensitivity, and manage digital twin databases.</p>", unsafe_allow_html=True)

# Fetch settings from session state
thresholds = st.session_state.thresholds
sensitivity = st.session_state.sensitivity

tab_alerts, tab_ml, tab_data = st.tabs([
    "🚨 Monitoring Thresholds", 
    "🔮 Machine Learning Calibration", 
    "💾 Telemetry Database Management"
])

with tab_alerts:
    st.markdown("### Operational Metric Threshold Alerts")
    st.markdown("<p style='color:#94a3b8;'>Customize threshold values that trigger warnings and critical alert badges across the monitoring panel.</p>", unsafe_allow_html=True)
    
    col_t1, col_t2 = st.columns(2)
    
    with col_t1:
        st.markdown("<h4>Warning Limits</h4>", unsafe_allow_html=True)
        cpu_w = st.slider("CPU Warning Level (%)", 50.0, 95.0, float(thresholds["cpu_warning"]), step=1.0)
        mem_w = st.slider("Memory Warning Level (%)", 50.0, 95.0, float(thresholds["mem_warning"]), step=1.0)
        disk_w = st.slider("Disk Warning Level (%)", 50.0, 95.0, float(thresholds["disk_warning"]), step=1.0)
        lat_w = st.slider("Latency Warning Level (ms)", 100.0, 1000.0, float(thresholds["latency_warning"]), step=10.0)
        err_w = st.number_input("Error Warning Threshold (errors/min)", 1, 20, int(thresholds["error_warning"]))
        
    with col_t2:
        st.markdown("<h4>Critical Limits</h4>", unsafe_allow_html=True)
        cpu_c = st.slider("CPU Critical Level (%)", 60.0, 99.0, float(thresholds["cpu_critical"]), step=1.0)
        mem_c = st.slider("Memory Critical Level (%)", 60.0, 99.0, float(thresholds["mem_critical"]), step=1.0)
        disk_c = st.slider("Disk Critical Level (%)", 60.0, 99.0, float(thresholds["disk_critical"]), step=1.0)
        lat_c = st.slider("Latency Critical Level (ms)", 200.0, 2000.0, float(thresholds["latency_critical"]), step=10.0)
        err_c = st.number_input("Error Critical Threshold (errors/min)", 5, 50, int(thresholds["error_critical"]))

    # Save button
    if st.button("💾 Apply Threshold Changes", use_container_width=True):
        st.session_state.thresholds["cpu_warning"] = cpu_w
        st.session_state.thresholds["cpu_critical"] = cpu_c
        st.session_state.thresholds["mem_warning"] = mem_w
        st.session_state.thresholds["mem_critical"] = mem_c
        st.session_state.thresholds["disk_warning"] = disk_w
        st.session_state.thresholds["disk_critical"] = disk_c
        st.session_state.thresholds["latency_warning"] = lat_w
        st.session_state.thresholds["latency_critical"] = lat_c
        st.session_state.thresholds["error_warning"] = err_w
        st.session_state.thresholds["error_critical"] = err_c
        
        # Force agents to reload thresholds
        st.session_state.monitoring_agent.thresholds = st.session_state.thresholds
        st.session_state.rca_agent.thresholds = st.session_state.thresholds
        
        st.success("Operational monitoring thresholds successfully updated! All dashboards refreshed.")
        st.rerun()

with tab_ml:
    st.markdown("### Failure Predictor Calibration")
    st.markdown("<p style='color:#94a3b8;'>Adjust the risk calculation multipliers. Higher sensitivity settings will classify servers into High or Critical risk categories at lower usage baselines.</p>", unsafe_allow_html=True)
    
    new_sensitivity = st.slider(
        "Model Sensitivity Multiplier", 
        0.5, 1.5, float(sensitivity), 
        step=0.05,
        help="Calibrates the probability threshold for risk categorization rules."
    )
    
    if st.button("🔮 Save Classifier Calibration", use_container_width=True):
        st.session_state.sensitivity = new_sensitivity
        st.success(f"Prediction model sensitivity successfully calibrated to {new_sensitivity}x.")
        st.rerun()

with tab_data:
    st.markdown("### Live Telemetry Database Reset")
    st.markdown("<p style='color:#ef4444;'>Warning: Resetting the database will purge all active telemetry records and generate a fresh time-series sequence. SRE adjustments are re-calculated.</p>", unsafe_allow_html=True)
    
    col_reset, col_spacer = st.columns([1, 2])
    with col_reset:
        if st.button("⚠️ Regenerate Metrics Database", use_container_width=True):
            with st.spinner("Purging old records and compiling new multi-variate telemetry streams..."):
                new_df = reset_dataset()
                st.session_state.df = new_df
                
                # Force ML Retraining on the new dataset
                st.session_state.prediction_agent.train(new_df)
                
                st.success("Digital twin telemetry database successfully regenerated!")
                st.rerun()
                
    st.markdown("<br/><hr style='border-color: #1f2937;'/><br/>", unsafe_allow_html=True)
    
    # Render table info
    st.markdown("#### Database Physical Statistics")
    st.markdown(
        f"""
        - **Total Records (Rows)**: `{len(st.session_state.df)} rows`
        - **Total Fields (Columns)**: `{len(st.session_state.df.columns)} metrics`
        - **Physical File Path**: `{os.path.join(os.getcwd(), 'data', 'metrics.csv')}`
        - **Last Metric Refresh**: `{st.session_state.df.iloc[-1]['Timestamp']}`
        """
    )
