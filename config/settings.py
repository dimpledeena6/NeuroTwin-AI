"""
NeuroTwin AI - Centralized Settings and Threshold Configurations.
Defines system thresholds, server definitions, service details, and default parameters
for anomaly detection and risk classification.
"""

import os

# Base Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Ensure directories exist
for directory in [DATA_DIR, MODELS_DIR, REPORTS_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Dataset Config
METRICS_FILE = os.path.join(DATA_DIR, "metrics.csv")
NUM_ROWS = 1000

# Enterprise Infrastructure Definitions
SERVERS = [
    "prod-app-server-01",
    "prod-app-server-02",
    "prod-db-cluster-01",
    "prod-db-cluster-02",
    "prod-cache-node-01",
    "prod-auth-gateway-01",
    "staging-app-server-01",
    "dev-sandbox-server-01"
]

SERVICES = [
    "Authentication Service",
    "Payment Gateway Service",
    "User Profile Service",
    "Inventory Search Service",
    "Notification Dispatcher",
    "Data Analytics Pipeline",
    "Database Read Replica"
]

ENVIRONMENTS = ["Production", "Staging", "Development"]

# Default System Monitoring Thresholds
DEFAULT_THRESHOLDS = {
    "cpu_warning": 80.0,       # %
    "cpu_critical": 90.0,      # %
    "mem_warning": 85.0,       # %
    "mem_critical": 95.0,      # %
    "disk_warning": 85.0,      # %
    "disk_critical": 92.0,      # %
    "latency_warning": 400.0,  # ms
    "latency_critical": 800.0, # ms
    "error_warning": 5.0,      # count per minute
    "error_critical": 15.0     # count per minute
}

# Machine Learning Prediction Settings
MODEL_PARAMS = {
    "test_size": 0.2,
    "random_state": 42,
    "sensitivity_default": 0.75, # multiplier for probability thresholds
    "model_filename": os.path.join(MODELS_DIR, "failure_predictor.joblib")
}
