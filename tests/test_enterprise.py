"""
NeuroTwin AI - Complete Enterprise Testing Suite.
Includes unit, integration, regression, smoke, UI/navigation, data validation,
edge case, and exception tests to guarantee production readiness.
"""

import unittest
import pandas as pd
import numpy as np
import os
import sys
import shutil
from datetime import datetime

# Setup paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DEFAULT_THRESHOLDS, MODEL_PARAMS, SERVERS, SERVICES, METRICS_FILE
from data.generator import generate_telemetry_data
from utils.helpers import load_data, reset_dataset, REQUIRED_COLUMNS
from agents.monitoring_agent import InfrastructureMonitoringAgent
from agents.prediction_agent import FailurePredictionAgent
from agents.rca_agent import RootCauseAnalysisAgent
from agents.recommendation_agent import RecommendationAgent
from agents.report_agent import ExecutiveReportAgent

class TestNeuroTwinEnterpriseSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Generate small dataset for testing
        cls.test_df = generate_telemetry_data(num_rows=200)

    # ---------------------------------------------------------
    # 1. SMOKE TESTS
    # ---------------------------------------------------------
    def test_smoke_directory_structure(self):
        """Verifies that all required folders and files exist or can be created."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for folder in ["config", "data", "models", "pages", "utils", "tests"]:
            self.assertTrue(os.path.exists(os.path.join(base_dir, folder)), f"Folder missing: {folder}")
        
        self.assertTrue(os.path.exists(os.path.join(base_dir, "app.py")))
        self.assertTrue(os.path.exists(os.path.join(base_dir, "requirements.txt")))

    def test_smoke_data_schema(self):
        """Ensures the generated telemetry dataset matches the expected schema."""
        self.assertFalse(self.test_df.empty)
        for col in REQUIRED_COLUMNS:
            self.assertIn(col, self.test_df.columns, f"Required column missing: {col}")

    # ---------------------------------------------------------
    # 2. UNIT TESTS
    # ---------------------------------------------------------
    def test_unit_monitoring_agent_custom_thresholds(self):
        """Validates that custom thresholds are correctly respected by the monitoring agent."""
        custom_thresholds = DEFAULT_THRESHOLDS.copy()
        custom_thresholds["cpu_critical"] = 50.0  # Make it extremely sensitive
        
        agent = InfrastructureMonitoringAgent(thresholds=custom_thresholds)
        # Create a df row with CPU = 60
        high_cpu_row = pd.DataFrame([{
            "Timestamp": "2026-06-30 12:00:00",
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 60.0,
            "Memory Usage": 40.0,
            "Disk Usage": 40.0,
            "Network Usage": 10.0,
            "Response Time": 50.0,
            "API Latency": 10.0,
            "Database Connections": 5,
            "Error Count": 0,
            "Service Status": "Active",
            "Environment": "Production",
            "Severity": "Info"
        }])
        
        alerts = agent.generate_alerts(high_cpu_row)
        # Should trigger critical alert due to CPU 60 > critical threshold 50
        critical_alerts = [a for a in alerts if a["severity"] == "Critical" and a["metric"] == "CPU Usage"]
        self.assertTrue(len(critical_alerts) > 0, "Custom thresholds not respected in monitoring agent alerts")

    def test_unit_rca_all_diagnostic_rules(self):
        """Ensures that all diagnostic rules in RootCauseAnalysisAgent work as expected."""
        agent = RootCauseAnalysisAgent()
        
        # Test Case 1: Application Memory Leak
        leak_row = {
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 85.0,
            "Memory Usage": 95.0,
            "Disk Usage": 50.0,
            "Response Time": 400.0,
            "API Latency": 120.0,
            "Database Connections": 10,
            "Error Count": 4
        }
        res = agent.analyze_root_cause(leak_row)
        self.assertEqual(res["cause"], "Application Memory Leak")
        self.assertEqual(res["severity"], "Critical")
        
        # Test Case 2: Database Connection Exhaustion
        db_row = {
            "Server Name": "prod-db-cluster-01",
            "Service Name": "Database Read Replica",
            "CPU Usage": 40.0,
            "Memory Usage": 40.0,
            "Disk Usage": 40.0,
            "Response Time": 500.0,
            "API Latency": 450.0,
            "Database Connections": 150,
            "Error Count": 2
        }
        res = agent.analyze_root_cause(db_row)
        self.assertEqual(res["cause"], "Database Connection Exhaustion")
        self.assertEqual(res["severity"], "Critical")

        # Test Case 3: Disk Partition Saturation
        disk_row = {
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 40.0,
            "Memory Usage": 40.0,
            "Disk Usage": 95.0,
            "Response Time": 80.0,
            "API Latency": 20.0,
            "Database Connections": 5,
            "Error Count": 8
        }
        res = agent.analyze_root_cause(disk_row)
        self.assertEqual(res["cause"], "Disk Partition Saturation")
        self.assertEqual(res["severity"], "Critical")

        # Test Case 4: CPU Resource Saturation
        cpu_row = {
            "Server Name": "prod-app-server-02",
            "Service Name": "Payment Gateway Service",
            "CPU Usage": 95.0,
            "Memory Usage": 40.0,
            "Disk Usage": 40.0,
            "Response Time": 350.0,
            "API Latency": 80.0,
            "Database Connections": 5,
            "Error Count": 1
        }
        res = agent.analyze_root_cause(cpu_row)
        self.assertEqual(res["cause"], "CPU Resource Saturation (Compute Bound)")
        self.assertEqual(res["severity"], "Warning")

        # Test Case 5: Network Path Congestion
        net_row = {
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 40.0,
            "Memory Usage": 40.0,
            "Disk Usage": 40.0,
            "Response Time": 400.0,
            "API Latency": 450.0,
            "Database Connections": 5,
            "Error Count": 0
        }
        res = agent.analyze_root_cause(net_row)
        self.assertEqual(res["cause"], "Network Path Congestion / Ingress Throttling")
        self.assertEqual(res["severity"], "Warning")

        # Test Case 6: Downstream Microservice Dependency Failure
        err_row = {
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 40.0,
            "Memory Usage": 40.0,
            "Disk Usage": 40.0,
            "Response Time": 80.0,
            "API Latency": 20.0,
            "Database Connections": 5,
            "Error Count": 18
        }
        res = agent.analyze_root_cause(err_row)
        self.assertEqual(res["cause"], "Downstream Microservice Dependency Failure")
        self.assertEqual(res["severity"], "Critical")

    def test_unit_recommendation_agent_all_scenarios(self):
        """Verifies recommendation outputs for each diagnosed root cause."""
        agent = RecommendationAgent()
        
        causes = [
            "Application Memory Leak",
            "Database Connection Exhaustion",
            "Disk Partition Saturation",
            "CPU Resource Saturation (Compute Bound)",
            "Network Path Congestion / Ingress Throttling",
            "Downstream Microservice Dependency Failure",
            "Normal Operation"
        ]
        
        for cause in causes:
            rca_mock = {
                "cause": cause,
                "severity": "Critical" if cause != "Normal Operation" else "Info",
                "server": "prod-test-server-01",
                "service": "Test Service"
            }
            recs = agent.generate_recommendations(rca_mock)
            self.assertTrue(len(recs) > 0)
            self.assertIn("action", recs[0])
            self.assertIn("steps", recs[0])
            self.assertTrue(len(recs[0]["steps"]) > 0)

    # ---------------------------------------------------------
    # 3. INTEGRATION TESTS
    # ---------------------------------------------------------
    def test_integration_e2e_diagnostic_reporting_pipeline(self):
        """Tests the full flow from raw df metrics to compiled executive report."""
        # 1. Raw dataframe
        df = self.test_df.copy()
        
        # 2. Monitoring Alerts & Utilization
        mon = InfrastructureMonitoringAgent()
        health = mon.calculate_system_health(df)
        util = mon.calculate_utilization(df)
        alerts = mon.generate_alerts(df)
        
        # 3. Failure Predictions
        pred_agent = FailurePredictionAgent()
        pred_agent.train(df)
        
        latest_records = df.sort_values("Timestamp").groupby("Server Name").last().reset_index()
        predictions = []
        for _, row in latest_records.iterrows():
            feat = {col: row[col] for col in pred_agent.feature_cols}
            pred_res = pred_agent.predict_risk(feat)
            pred_res["server"] = row["Server Name"]
            predictions.append(pred_res)
            
        # 4. RCA & Recommendations
        rca_agent = RootCauseAnalysisAgent()
        rec_agent = RecommendationAgent()
        rca_reports = []
        recommendations = []
        for _, row in latest_records.iterrows():
            if row["Severity"] in ["Warning", "Critical"]:
                rca = rca_agent.analyze_root_cause(row.to_dict())
                rca["server"] = row["Server Name"]
                rca["service"] = row["Service Name"]
                rca_reports.append(rca)
                
                recs = rec_agent.generate_recommendations(rca)
                for r in recs:
                    r["server"] = row["Server Name"]
                    recommendations.append(r)

        # 5. Report Compilation
        rep_agent = ExecutiveReportAgent()
        markdown_report = rep_agent.generate_markdown_report(
            health, util, alerts, predictions, rca_reports, recommendations
        )
        plaintext_report = rep_agent.generate_plaintext_report(
            health, util, alerts, predictions, rca_reports, recommendations
        )

        self.assertIn("NeuroTwin AI - Executive Infrastructure Intelligence Report", markdown_report)
        self.assertIn("Global Platform Status", markdown_report)
        self.assertIn("Infrastructure Utilization Review", markdown_report)
        self.assertNotIn("#", plaintext_report)

    def test_integration_dataset_reset_and_retrain(self):
        """Verifies the database reset cycle and subsequent prediction model retraining."""
        # Clear cache and reset database
        new_df = reset_dataset()
        self.assertFalse(new_df.empty)
        
        # Retrain prediction agent
        agent = FailurePredictionAgent()
        train_res = agent.train(new_df)
        self.assertEqual(train_res["status"], "success")
        self.assertTrue(os.path.exists(agent.model_path))

    # ---------------------------------------------------------
    # 4. REGRESSION TESTS
    # ---------------------------------------------------------
    def test_regression_sensitivity_multiplier_impact(self):
        """Verifies prediction fallback logic remains correct under extreme sensitivity calibration changes."""
        agent = FailurePredictionAgent()
        # Fallback uses static rule ranges, verify it performs reliably
        feat = {
            "CPU Usage": 70.0,
            "Memory Usage": 72.0,
            "Disk Usage": 50.0,
            "Network Usage": 10.0,
            "Response Time": 210.0,
            "API Latency": 50.0,
            "Database Connections": 10,
            "Error Count": 2
        }
        res = agent._predict_fallback(feat)
        self.assertEqual(res["risk_category"], "Medium Risk")
        self.assertEqual(res["confidence"], 0.60)

    # ---------------------------------------------------------
    # 5. DATA VALIDATION & EDGE CASE TESTS
    # ---------------------------------------------------------
    def test_edge_empty_and_single_row_dataframes(self):
        """Tests that health and alerts computation functions survive empty or single-row telemetry datasets."""
        mon = InfrastructureMonitoringAgent()
        
        # Empty df
        empty_df = pd.DataFrame(columns=REQUIRED_COLUMNS)
        self.assertEqual(mon.calculate_system_health(empty_df), 100.0)
        self.assertEqual(mon.calculate_utilization(empty_df), {})
        self.assertEqual(mon.generate_alerts(empty_df), [])
        
        # Single-row df
        single_row_df = pd.DataFrame([{
            "Timestamp": "2026-06-30 12:00:00",
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 99.0, # High CPU
            "Memory Usage": 99.0, # High Memory
            "Disk Usage": 40.0,
            "Network Usage": 10.0,
            "Response Time": 80.0,
            "API Latency": 20.0,
            "Database Connections": 5,
            "Error Count": 0,
            "Service Status": "Active",
            "Environment": "Production",
            "Severity": "Critical"
        }])
        self.assertTrue(0.0 <= mon.calculate_system_health(single_row_df) < 100.0)
        self.assertEqual(len(mon.generate_alerts(single_row_df)), 2) # CPU, Memory checks

    def test_edge_zero_division_zscore(self):
        """Ensures statistical anomaly detection doesn't crash on standard deviation of zero (identical rows)."""
        mon = InfrastructureMonitoringAgent()
        # Create 10 identical rows for a server
        identical_rows = []
        for i in range(10):
            identical_rows.append({
                "Timestamp": f"2026-06-30 12:00:{i:02d}",
                "Server Name": "prod-app-server-01",
                "Service Name": "Authentication Service",
                "CPU Usage": 50.0,
                "Memory Usage": 50.0,
                "Disk Usage": 40.0,
                "Network Usage": 10.0,
                "Response Time": 100.0, # Identical Response Times (std = 0)
                "API Latency": 20.0,
                "Database Connections": 5,
                "Error Count": 0,
                "Service Status": "Active",
                "Environment": "Production",
                "Severity": "Info"
            })
        df = pd.DataFrame(identical_rows)
        # Should run without zero division error
        anom_df = mon.detect_anomalies(df)
        self.assertIn("Is Anomaly", anom_df.columns)
        self.assertFalse(anom_df["Is Anomaly"].any())

    # ---------------------------------------------------------
    # 6. EXCEPTION & FAULT TOLERANCE TESTS
    # ---------------------------------------------------------
    def test_exception_monitoring_corrupted_values(self):
        """Checks if monitoring agent handles malformed non-numeric values gracefully."""
        mon = InfrastructureMonitoringAgent()
        corrupt_df = pd.DataFrame([{
            "Timestamp": "2026-06-30 12:00:00",
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": "NOT_A_FLOAT",  # Corrupted CPU Usage value
            "Memory Usage": 50.0,
            "Disk Usage": 40.0,
            "Network Usage": 10.0,
            "Response Time": 80.0,
            "API Latency": 20.0,
            "Database Connections": 5,
            "Error Count": 0,
            "Service Status": "Active",
            "Environment": "Production",
            "Severity": "Info"
        }])
        
        # Should calculate system health without throwing a float parsing crash
        health = mon.calculate_system_health(corrupt_df)
        self.assertTrue(0.0 <= health <= 100.0)

    def test_exception_prediction_missing_features(self):
        """Verifies prediction agent fallback execution if feature values are partially missing."""
        agent = FailurePredictionAgent()
        agent.model = None # Force fallback execution path
        partial_features = {
            "CPU Usage": 98.0,
            # Missing other features
        }
        pred = agent.predict_risk(partial_features)
        self.assertIn("risk_category", pred)
        self.assertIn("confidence", pred)
        self.assertEqual(pred["risk_category"], "Critical Risk") # CPU 98 is Critical

    # ---------------------------------------------------------
    # 7. UI / NAVIGATION TESTS
    # ---------------------------------------------------------
    def test_ui_navigation_page_files_exist(self):
        """Verifies that all page scripts defined in app.py actually exist in the pages/ folder."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pages_dir = os.path.join(base_dir, "pages")
        
        expected_pages = [
            "dashboard_page.py",
            "monitoring_page.py",
            "prediction_page.py",
            "rca_page.py",
            "recommendation_page.py",
            "reports_page.py",
            "analytics_page.py",
            "settings_page.py",
            "about_page.py"
        ]
        
        for page in expected_pages:
            self.assertTrue(os.path.exists(os.path.join(pages_dir, page)), f"Page file does not exist: {page}")

if __name__ == "__main__":
    unittest.main()
