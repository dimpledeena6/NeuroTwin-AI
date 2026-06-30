"""
NeuroTwin AI - UI & Chart Helper Utilities.
Handles dataset loading and resetting, Plotly charts formatting,
and CSS injections for dark theme enterprise style layouts.
"""

import os
import sys
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime
from typing import Dict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import METRICS_FILE
from data.generator import generate_telemetry_data

from utils.logger import logger

# Required telemetry columns for validation
REQUIRED_COLUMNS = [
    "Timestamp", "Server Name", "Service Name", "CPU Usage", "Memory Usage",
    "Disk Usage", "Network Usage", "Response Time", "API Latency",
    "Database Connections", "Error Count", "Service Status", "Environment", "Severity"
]

# Data Operations
@st.cache_data(ttl=60)
def load_data(force_regenerate: bool = False) -> pd.DataFrame:
    """
    Loads telemetry data. If it doesn't exist or is invalid/corrupt,
    generates a fresh copy. Caches result for performance.
    """
    df = None
    if not force_regenerate and os.path.exists(METRICS_FILE):
        try:
            df = pd.read_csv(METRICS_FILE)
            # Schema Validation Check
            missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
            if missing_cols:
                logger.warning(f"Schema integrity error. Missing columns in metrics file: {missing_cols}. Rebuilding...")
                df = None
            elif df.empty:
                logger.warning("Metrics file is empty. Rebuilding...")
                df = None
        except Exception as e:
            logger.error(f"Error reading metrics dataset file: {e}. Rebuilding database...", exc_info=True)
            df = None

    if df is None or force_regenerate:
        logger.info("Generating a fresh telemetry metrics dataset...")
        try:
            df = generate_telemetry_data(METRICS_FILE)
        except Exception as e:
            logger.critical(f"Failed to generate telemetry database: {e}. Creating fallback mock dataframe...", exc_info=True)
            # Create a simple 1-row fallback dataframe to avoid critical application crashes
            fallback_data = {col: [0 if col not in ["Timestamp", "Server Name", "Service Name", "Service Status", "Environment", "Severity"] else "N/A"] for col in REQUIRED_COLUMNS}
            fallback_data["Timestamp"] = [datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
            fallback_data["Service Status"] = ["Active"]
            fallback_data["Severity"] = ["Info"]
            df = pd.DataFrame(fallback_data)

    return df

def reset_dataset() -> pd.DataFrame:
    """
    Forces regeneration of the metrics dataset, clears Streamlit cache,
    and returns the fresh data.
    """
    logger.info("Database reset trigger fired. Clearing Streamlit cache...")
    st.cache_data.clear()
    return load_data(force_regenerate=True)

# Custom Enterprise CSS Injector
def inject_custom_css():
    """
    Injects custom CSS to style the Streamlit app to look like a premium enterprise dashboard
    similar to Datadog/Grafana (dark mode, clean borders, glassmorphism, nice typography).
    """
    css = """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    
    <style>
        /* Global CSS Overrides */
        * {
            font-family: 'Outfit', sans-serif !important;
        }
        code, pre, kbd, samp {
            font-family: 'JetBrains Mono', monospace !important;
        }
        
        /* Main Body Background and text */
        .stApp {
            background-color: #0d0f12;
            color: #e2e8f0;
        }
        
        /* Headers styling */
        h1, h2, h3, h4, h5, h6 {
            color: #ffffff !important;
            font-weight: 600 !important;
            letter-spacing: -0.02em;
        }
        
        /* Main metric cards */
        .metric-card {
            background-color: #161920;
            border: 1px solid #232936;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            transition: transform 0.2s, border-color 0.2s;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            border-color: #3b82f6;
        }
        
        .metric-card-title {
            font-size: 0.85rem;
            color: #94a3b8;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }
        
        .metric-card-value {
            font-size: 1.8rem;
            color: #ffffff;
            font-weight: 700;
            line-height: 1.1;
        }
        
        .metric-card-delta {
            font-size: 0.8rem;
            margin-top: 6px;
            display: flex;
            align-items: center;
        }
        .delta-positive { color: #10b981; }
        .delta-negative { color: #ef4444; }
        .delta-neutral { color: #64748b; }
        
        /* Status Badges */
        .badge {
            display: inline-flex;
            align-items: center;
            padding: 4px 8px;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.02em;
        }
        .badge-active { background-color: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.3); }
        .badge-degraded { background-color: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); }
        .badge-down { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
        
        .badge-info { background-color: rgba(59, 130, 246, 0.15); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.3); }
        .badge-warning { background-color: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.3); }
        .badge-critical { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
        
        /* Risk Badges */
        .risk-low { background-color: rgba(16, 185, 129, 0.15); color: #10b981; }
        .risk-medium { background-color: rgba(59, 130, 246, 0.15); color: #3b82f6; }
        .risk-high { background-color: rgba(245, 158, 11, 0.15); color: #f59e0b; }
        .risk-critical { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; }

        /* Streamlit widget modifications */
        div[data-testid="stSidebar"] {
            background-color: #0b0c10;
            border-right: 1px solid #1f2937;
        }
        div[data-testid="stSidebarNav"] {
            background-color: #0b0c10;
        }
        
        /* Table enhancements */
        div[data-testid="stTable"] table {
            background-color: #11141a;
            color: #e2e8f0;
            border: 1px solid #2d3748;
        }
        
        /* Streamlit expansions */
        .streamlit-expanderHeader {
            background-color: #161920 !important;
            border: 1px solid #232936 !important;
            border-radius: 8px !important;
        }
        
        /* Alert blocks */
        div[data-testid="stAlert"] {
            background-color: #161920;
            border: 1px solid #232936;
            color: #ffffff;
            border-radius: 8px;
        }
        
        /* Native Container card styling */
        div[data-testid="stVerticalBlockBorder"] {
            background-color: #161920 !important;
            border: 1px solid #232936 !important;
            border-radius: 12px !important;
            padding: 20px !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06) !important;
            margin-bottom: 10px !important;
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# Custom Card Component helper
def render_metric_card(title: str, value: str, delta: str = None, delta_type: str = "neutral"):
    """
    Renders a custom HTML metric card with clean styling.
    """
    delta_class = "delta-neutral"
    delta_symbol = ""
    
    if delta_type == "positive":
        delta_class = "delta-positive"
        delta_symbol = "▲"
    elif delta_type == "negative":
        delta_class = "delta-negative"
        delta_symbol = "▼"
        
    delta_html = f'<div class="metric-card-delta {delta_class}"><span>{delta_symbol} {delta}</span></div>' if delta else ''
    
    card_html = f"""
    <div class="metric-card">
        <div class="metric-card-title">{title}</div>
        <div class="metric-card-value">{value}</div>
        {delta_html}
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

# Plotly Color Palette Definitions
PLOTLY_THEME_LAYOUT = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font_color": "#94a3b8",
    "font_family": "Outfit",
    "xaxis": {
        "gridcolor": "#1f2937",
        "zeroline": False,
        "linecolor": "#2d3748",
    },
    "yaxis": {
        "gridcolor": "#1f2937",
        "zeroline": False,
        "linecolor": "#2d3748",
    },
    "margin": {"t": 40, "b": 40, "l": 40, "r": 20},
    "hovermode": "closest"
}

# Chart Generators
def make_health_gauge(health_score: float) -> go.Figure:
    """
    Generates a premium health score indicator gauge chart.
    """
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = health_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "SYSTEM HEALTH INDEX", 'font': {'size': 14, 'color': '#ffffff'}},
        gauge = {
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8"},
            'bar': {'color': "#3b82f6", 'thickness': 0.25},
            'bgcolor': "#161920",
            'borderwidth': 1,
            'bordercolor': "#232936",
            'steps': [
                {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.15)'},
                {'range': [50, 80], 'color': 'rgba(245, 158, 11, 0.15)'},
                {'range': [80, 100], 'color': 'rgba(16, 185, 129, 0.15)'}
            ],
            'threshold': {
                'line': {'color': "#10b981", 'width': 3},
                'thickness': 0.8,
                'value': 90
            }
        }
    ))
    fig.update_layout(
        height=220,
        margin={"t": 30, "b": 10, "l": 20, "r": 20},
        paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def make_metrics_line_chart(df: pd.DataFrame, metric: str, title: str) -> go.Figure:
    """
    Generates a time-series line chart for infrastructure metrics with color-coded nodes.
    """
    fig = px.line(
        df, 
        x="Timestamp", 
        y=metric, 
        color="Server Name", 
        title=title,
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig.update_layout(PLOTLY_THEME_LAYOUT)
    fig.update_traces(line=dict(width=2.0))
    return fig

def make_anomaly_scatter_chart(df: pd.DataFrame, title: str) -> go.Figure:
    """
    Plots response times with marked anomaly events.
    """
    # Ensure anomalies are labeled
    normal_df = df[~df["Is Anomaly"]]
    anomaly_df = df[df["Is Anomaly"]]
    
    fig = go.Figure()
    
    # Plot normal points
    fig.add_trace(go.Scatter(
        x=normal_df["Timestamp"],
        y=normal_df["Response Time"],
        mode='markers',
        name='Normal Execution',
        marker=dict(color='#3b82f6', size=6, opacity=0.6)
    ))
    
    # Plot anomaly points
    fig.add_trace(go.Scatter(
        x=anomaly_df["Timestamp"],
        y=anomaly_df["Response Time"],
        mode='markers',
        name='Statistical Anomaly',
        marker=dict(color='#ef4444', size=10, symbol='circle-x', line=dict(color='#ffffff', width=1))
    ))
    
    fig.update_layout(PLOTLY_THEME_LAYOUT)
    fig.update_layout(
        title=title,
        xaxis_title="Timeline",
        yaxis_title="Response Time (ms)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    return fig

def make_pie_chart(df: pd.DataFrame, col: str, title: str, colors: Dict[str, str] = None) -> go.Figure:
    """
    Generates a donut pie chart.
    """
    counts = df[col].value_counts().reset_index()
    counts.columns = [col, 'count']
    
    if colors:
        fig = px.pie(
            counts, 
            values='count', 
            names=col, 
            hole=0.45,
            title=title,
            color=col,
            color_discrete_map=colors
        )
    else:
        fig = px.pie(
            counts, 
            values='count', 
            names=col, 
            hole=0.45,
            title=title,
            color_discrete_sequence=px.colors.qualitative.Safe
        )
    fig.update_layout(PLOTLY_THEME_LAYOUT)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def make_horizontal_bar(df: pd.DataFrame, x_col: str, y_col: str, title: str) -> go.Figure:
    """
    Generates a sleek horizontal bar chart.
    """
    fig = px.bar(
        df, 
        x=x_col, 
        y=y_col, 
        orientation='h', 
        title=title,
        color=y_col,
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig.update_layout(PLOTLY_THEME_LAYOUT)
    fig.update_layout(showlegend=False)
    return fig

