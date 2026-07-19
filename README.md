# NeuroTwin AI

🔗 Live Website: https://neurotwin-ai-v9blss4rjpanspkmfehczd.streamlit.app/

### Autonomous Enterprise Digital Twin Intelligence Platform

NeuroTwin AI is an enterprise-grade observability and digital twin simulation platform. It is designed to run entirely **offline**, providing site reliability engineers (SREs), DevOps operators, and platform architects with automated anomaly detection, predictive failure forecasts, deterministic root cause analyses, and prioritized operations runbooks.

---

## 1. Project Overview & Architecture

NeuroTwin AI continuously models host and service components within virtualized cloud boundaries. By analyzing multi-variate telemetry streams (CPU, memory, disk, network, queue latency, DB connection saturation, and error rates), the platform translates operational metrics into structured system-health dimensions.

### High-Level Architecture Blueprint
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

### Application Flow Diagram
```mermaid
flowchart TD
    Start([Launch Platform]) --> LoadData[Load Telemetry CSV]
    LoadData --> CheckModel{ML Model Trained?}
    CheckModel -->|No| TrainModel[Train Random Forest Classifier]
    CheckModel -->|Yes| RenderDashboard[Render Dashboard UI]
    TrainModel --> RenderDashboard
    RenderDashboard --> UserAction{User Selection}
    UserAction -->|Monitoring| RenderCharts[Render Telemetry Charts & Outliers]
    UserAction -->|Prediction| RunInference[Evaluate Failure Probability & Risk]
    UserAction -->|RCA| DiagnosFaults[Correlate Saturations & Dependency Trace]
    UserAction -->|Runbooks| ExecMitigations[Simulate Automated Runbooks]
    UserAction -->|Reports| ExportBriefs[Generate MD / TXT Report Downloads]
```

### AI Agent Workflow Diagram
```mermaid
flowchart LR
    Metrics[Telemetry Metrics] --> MA[Monitoring Agent]
    MA -->|System Health & Alerts| UI[Dashboard Interface]
    MA -->|Feature Columns| PA[Failure Prediction Agent]
    PA -->|Probability & Risk Scores| UI
    MA -->|Alert Flags| RCA[Root Cause Agent]
    RCA -->|Primary Stressor & Chain| RA[Recommendation Agent]
    RA -->|Priority Action Runbooks| UI
    UI -->|Export Signal| EA[Executive Report Agent]
    EA -->|Markdown/TXT Brief| Downloader([User Download])
```

### Functional Data Flow Diagram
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

### Component Architecture
```mermaid
classDiagram
    class InfrastructureMonitoringAgent {
        +dict thresholds
        +calculate_system_health(df) float
        +calculate_utilization(df) dict
        +detect_anomalies(df) DataFrame
        +generate_alerts(df) list
    }
    class FailurePredictionAgent {
        +str model_path
        +list feature_cols
        +train(df) dict
        +predict_risk(feature_dict) dict
        +predict_dataframe(df) DataFrame
    }
    class RootCauseAnalysisAgent {
        +dict thresholds
        +analyze_root_cause(row) dict
        +batch_rca(df) list
    }
    class RecommendationAgent {
        +generate_recommendations(rca_report) list
    }
    class ExecutiveReportAgent {
        +generate_markdown_report() str
        +generate_plaintext_report() str
    }
    
    InfrastructureMonitoringAgent <.. RootCauseAnalysisAgent : provides alerts
    RootCauseAnalysisAgent --> RecommendationAgent : provides diagnostic reports
    ExecutiveReportAgent <.. InfrastructureMonitoringAgent : fetches summaries
    ExecutiveReportAgent <.. FailurePredictionAgent : fetches risks
```

---

## 2. Business Problem & Solution

### Primary Business Problem
Unplanned cloud infrastructure outages cost modern enterprises upwards of **$9,000 per minute**. Legacy monitoring suites mostly detect failures *after* they occur, forcing engineering teams into a reactive, high-stress posture. Standard anomaly warning triggers often trigger alert fatigue, drowning critical warning signs in statistical noise.

### Business Solution
NeuroTwin AI creates an offline telemetry digital twin of critical clusters. 
- **Predictive Identification**: An offline Scikit-Learn classifier identifies failure likelihood before systems crash.
- **Root Cause Isolation**: An intelligent local reasoning engine evaluates multiple system stress factors to flag specific anomalies (e.g., Memory Leaks, DB Exhaustion, Disk Saturation).
- **Prescribed Mitigations**: The platform matches root causes with actionable operations runbooks and automated simulation controllers, reducing mean time to recovery (MTTR).

---

## 3. Technology Stack

NeuroTwin AI is constructed to function strictly offline in air-gapped secure datacenters:
- **Presentation Layer**: Streamlit (v1.35.0+) utilizing a custom, high-contrast dark theme, dashboard grids, and navigation sidebars.
- **Analytics & Plotting**: Plotly Express & Plotly Graph Objects for high-performance interactive charting.
- **Machine Learning Core**: Scikit-Learn (Random Forest Ensemble) for multi-class failure risk forecasting.
- **Telemetry Layer**: Pandas & NumPy for high-throughput statistics, Z-score outlier tracking, and rolling window aggregations.

---

## 4. Project Folder Structure

The project code is compartmentalized into discrete logical boundaries:

```text
NeuroTwinAI/
├── app.py                     # Streamlit entry point & global state router
├── requirements.txt           # Python dependency specifications
├── LICENSE                    # MIT Open-Source licensing details
├── .gitignore                 # Version control exclusions
├── README.md                  # System blueprints & user manuals
├── config/
│   └── settings.py            # Central settings, server lists & monitoring thresholds
├── data/
│   └── generator.py           # Correlated multi-variate telemetry generator
├── agents/
│   ├── __init__.py            # Agent package initializer
│   ├── monitoring_agent.py    # Agent 1: Health calculations, alert thresholds, Z-Scores
│   ├── prediction_agent.py    # Agent 2: RandomForest training & risk probability inference
│   ├── rca_agent.py           # Agent 3: Rule-based root cause analysis & dependency chains
│   ├── recommendation_agent.py# Agent 4: Prioritized operations runbook generator
│   └── report_agent.py        # Agent 5: Executive report assembler (MD / TXT)
├── utils/
│   └── helpers.py             # UI design stylesheets, metric cards, Plotly builders
├── pages/
│   ├── dashboard_page.py      # Main operations control panel view
│   ├── monitoring_page.py     # Metric trends and statistical anomaly scanner
│   ├── prediction_page.py     # ML models performance graphs & stress test sandbox
│   ├── rca_page.py            # Local diagnostic root cause tracing dashboard
│   ├── recommendation_page.py # Incident mitigation runbooks & script simulator
│   ├── reports_page.py        # Downloadable incident reporting templates
│   ├── analytics_page.py      # Histograms, density trends, and long-term health lines
│   ├── settings_page.py       # Live alert threshold sliders & data resets
│   └── about_page.py          # Architectural documentation & developer manuals
└── tests/
    └── test_agents.py         # Automated unit test suite
```

---

## 5. Installation & Run Guide

### Step 1: Clone and Set Up Virtual Environment
```bash
# Enter project directory
cd NeuroTwinAI

# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Linux/macOS
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run Automated Unit Tests
```bash
python -m unittest tests/test_agents.py
```

### Step 4: Run Application
```bash
streamlit run app.py
```
The platform will automatically spin up, generate a telemetry database at `data/metrics.csv` containing 1,000 baseline records, pre-train the Random Forest classifier model, and serve the dashboard locally.

---

## 6. AI Agent Details & Workflows

Each agent behaves as a distinct, reusable class that exposes clean methods:

- **Monitoring Agent**: Exposes `.calculate_system_health()`, `.calculate_utilization()`, and `.detect_anomalies()`. It processes statistical z-scores on response times:
  $$Z = \frac{x - \mu}{\sigma}$$
  If $Z > 2.5$, the record is flagged as a statistical anomaly.
  
- **Failure Prediction Agent**: Engineers categorical targets (0: Low, 1: Medium, 2: High, 3: Critical) based on telemetry resource margins. Trains a 100-tree `RandomForestClassifier` with balanced class weights. Exposes `.predict_risk()` which returns:
  - Classification label
  - Prediction confidence score (probability of the predicted class)
  - Probability vector for all categories
  
- **RCA Agent**: Exposes `.analyze_root_cause()`. Checks metrics combinations using deterministic rules to diagnose resource bottlenecks (e.g. Memory Leaks, DB Exhaustion, Disk Saturation). Returns explanation strings, downstream affected microservices lists, and business impact vectors.

- **Recommendation Agent**: Takes diagnostic payloads and returns prioritized corrective runs, complete with recovery time estimations (e.g., "5 minutes") and instructions.

- **Report Agent**: Merges lists and stats into structured, downloadable markdown tables, headers, and clean plain text blocks.

---

## 7. Future Enhancements

- **Autonomous Closed-Loop Mitigation**: Enable webhooks that connect to Kubernetes or Docker APIs to trigger automated container recycles, log rotates, or horizontal auto-scalers directly from the dashboard.
- **Offline LLM Integration**: Incorporate small local models (e.g., Llama-3-8B-Instruct via llama.cpp) to translate diagnostics outputs into natural language conversational summaries offline.
- **Time-Series Forecasting**: Replace classification models with multi-step-ahead LSTM or Prophet neural networks to predict metrics thresholds violations hours in advance.

---

## 8. License & Author

- **License**: MIT Open-Source License
- **Author**: NeuroTwin AI Contributors
- **Acknowledgements**: Developed with reference to enterprise SRE guidelines published by Google, Datadog, and Netflix Observability.
