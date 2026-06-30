"""
NeuroTwin AI - About Page.
Contains detailed project documentation, architectural specifications,
installation guides, project workflow details, and AI agent role breakdowns.
"""

import streamlit as st

# Page Header
st.markdown("<h1 style='margin-bottom: 5px;'>System Architecture & Documentation</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #94a3b8; font-size: 1rem; margin-bottom: 25px;'>Technical blueprints, agent workflows, installation procedures, and developer guides.</p>", unsafe_allow_html=True)

tab_blueprints, tab_agents, tab_setup, tab_dev = st.tabs([
    "📐 System Blueprints",
    "🤖 Modular AI Agents",
    "🔌 Deployment & Setup",
    "💻 Developer Handbook"
])

with tab_blueprints:
    st.markdown("### High-Level Architecture Blueprint</h3>", unsafe_allow_html=True)
    st.markdown(
        """
        The NeuroTwin AI platform is built around **Clean Architecture** and **SOLID Principles**, decoupling the data collection, predictive inference, and report compilation layers from the interactive presentation tier.
        
        ```mermaid
        flowchart TD
            User([SRE / DevOps Operator]) --> |Interacts| Dashboard[Streamlit Presentation Layer]
            Dashboard --> |Queries| MonitoringAgent[1. Monitoring Agent]
            Dashboard --> |Requests Predict| PredictionAgent[2. Failure Prediction Agent]
            Dashboard --> |Triggers Diagnostic| RCAAgent[3. Root Cause Agent]
            
            MonitoringAgent --> |Alert Streams| Dashboard
            PredictionAgent --> |ML Risk Score| Dashboard
            RCAAgent --> |Diagnostics & Dependency| RecommendationAgent[4. Recommendation Agent]
            
            RecommendationAgent --> |Runbook Steps| Dashboard
            
            Dashboard --> |Trigger Export| ExecutiveReportAgent[5. Report Agent]
            ExecutiveReportAgent --> |Download File| User
            
            TelemetryData[(Local Telemetry Database: CSV)] --> |Reads Metric| MonitoringAgent
            TelemetryData --> |Trains Model| PredictionAgent
            
            subgraph Machine Learning Tier
                PredictionAgent --> |Saves/Loads| RandomForest[Scikit-Learn Random Forest Model]
            end
        ```
        """
    )
    
    st.markdown("### Functional Data Flow Diagram</h3>", unsafe_allow_html=True)
    st.markdown(
        """
        ```mermaid
        sequenceDiagram
            autonumber
            participant DB as Telemetry Database
            participant MA as Monitoring Agent
            participant PA as Failure Prediction Agent
            participant RCA as Root Cause Agent
            participant RA as Recommendation Agent
            participant UI as Streamlit UI
            
            UI->>DB: Load Telemetry Records
            DB->>UI: Metrics Dataframe
            UI->>MA: Process Current Baseline Metrics
            MA->>UI: Health Score, Utilizations & Alert Lists
            UI->>PA: Run Risk Inference
            PA->>UI: Classification Probabilities (Low, Med, High, Crit)
            UI->>RCA: Trigger Diagnostics on Warnings/Criticals
            RCA->>UI: Root Cause Identification & Affected Services
            UI->>RA: Request Mitigations for Diagnosed Causes
            RA->>UI: Actionable Runbook Resolution Steps
        ```
        """
    )

with tab_agents:
    st.markdown("### AI Agent Directory</h3>", unsafe_allow_html=True)
    st.markdown(
        """
        NeuroTwin AI coordinates five specialized modular agents inside `agents/` to execute real-time observability:
        
        1. **Infrastructure Monitoring Agent (`monitoring_agent.py`)**
           - **Responsibility**: Calculates general system health scores, processes utilization metrics (current, average, max), and checks thresholds to spawn Warning or Critical alerts.
           - **Methodologies**: Weighted scoring indexes, statistical anomaly detection using Standard Deviation (Z-scores).
           
        2. **Failure Prediction Agent (`prediction_agent.py`)**
           - **Responsibility**: Predicts failure probability and classifies operational hosts into Low, Medium, High, or Critical risk.
           - **Methodologies**: Offline Random Forest classification (Scikit-Learn) with serialized outputs saved in `models/`.
           
        3. **Root Cause Analysis (RCA) Agent (`rca_agent.py`)**
           - **Responsibility**: Discovers why failures or degradations occur by identifying symptoms and tracing dependency paths.
           - **Methodologies**: Local deterministic reasoning rules mapping metrics (e.g. CPU + Memory + Latency) to failure patterns.
           
        4. **Recommendation Agent (`recommendation_agent.py`)**
           - **Responsibility**: Prescribes step-by-step procedures to resolve issues, prioritized by severity.
           - **Methodologies**: Generates custom operations runbooks including estimated effort and impact analysis.
           
        5. **Executive Report Agent (`report_agent.py`)**
           - **Responsibility**: Formulates diagnostic results and metrics summaries into files.
           - **Methodologies**: Generates Markdown and plain-text executive-ready briefs for download.
        """
    )

with tab_setup:
    st.markdown("### Offline Local Installation Guide</h3>", unsafe_allow_html=True)
    st.markdown(
        """
        Because NeuroTwin AI is fully local and offline, it does not require external cloud endpoints, API keys, or active network connections.
        
        #### System Requirements:
        - Python 3.9, 3.10, or 3.11
        - Streamlit, Pandas, NumPy, Scikit-learn, and Plotly
        
        #### 1. Setup Environment
        ```bash
        # Clone or copy the project files to your server
        cd NeuroTwinAI
        
        # Create a python virtual environment
        python -m venv .venv
        
        # Activate environment (Windows)
        .venv\\Scripts\\activate
        
        # Activate environment (Linux / macOS)
        source .venv/bin/activate
        ```
        
        #### 2. Install Dependencies
        ```bash
        pip install -r requirements.txt
        ```
        
        #### 3. Run Application
        ```bash
        streamlit run app.py
        ```
        The platform will automatically generate sample datasets, train the offline Random Forest model, and start the local server.
        """
    )

with tab_dev:
    st.markdown("### Developer Handbook</h3>", unsafe_allow_html=True)
    st.markdown(
        """
        #### Project Directory Architecture:
        ```text
        NeuroTwinAI/
        ├── app.py                     # Streamlit Main Router
        ├── requirements.txt           # Package Dependencies
        ├── LICENSE                    # MIT Open-Source License
        ├── .gitignore                 # VCS ignores (cached models, CSV data)
        ├── config/
        │   └── settings.py            # Central Configuration & Warning Thresholds
        ├── data/
        │   └── generator.py           # Multi-variate Telemetry Data Generator
        ├── agents/
        │   ├── __init__.py            # Module Initializer
        │   ├── monitoring_agent.py    # Agent 1 (Observability, Alerts, Z-Scores)
        │   ├── prediction_agent.py    # Agent 2 (Random Forest Classifier)
        │   ├── rca_agent.py           # Agent 3 (Determinant Reasoning)
        │   ├── recommendation_agent.py# Agent 4 (Runbook Assembler)
        │   └── report_agent.py        # Agent 5 (Report Renderer)
        ├── utils/
        │   └── helpers.py             # UI Theme CSS, Custom Cards, Plotly Line/Pie charts
        ├── pages/
        │   ├── dashboard_page.py      # Operations Control Page
        │   ├── monitoring_page.py     # Live Observability Page
        │   ├── prediction_page.py     # ML Forecast & Simulator Sandbox Page
        │   ├── rca_page.py            # Diagnostic Root Cause Page
        │   ├── recommendation_page.py # Runbook Center Page
        │   ├── reports_page.py        # Incident Reports Export Page
        │   ├── analytics_page.py      # Trend Analytics Page
        │   ├── settings_page.py       # Configuration Adjustments Page
        │   └── about_page.py          # Architecture Blueprint Page
        └── tests/
            └── test_agents.py         # Automated Unit Tests
        ```
        
        #### How to run automated unit tests:
        ```bash
        python -m unittest tests/test_agents.py
        ```
        
        #### Designing New RCA Rules:
        To write additional reasoning logic, modify the `analyze_root_cause` method inside [rca_agent.py](file:///c:/Users/dimpl/OneDrive/Documents/NeuroTwin%20Ai/agents/rca_agent.py). Match the specific telemetry limits to return a structured cause, explanation, and dependency chain.
        """
    )
