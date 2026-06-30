"""
NeuroTwin AI - Unit Tests and Project Validation.
Validates the mathematical modeling, machine learning predictions, 
rule-based diagnostics, and reporting capabilities of the AI Agents.
"""

import unittest
import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DEFAULT_THRESHOLDS
from data.generator import generate_telemetry_data
from agents.monitoring_agent import InfrastructureMonitoringAgent
from agents.prediction_agent import FailurePredictionAgent
from agents.rca_agent import RootCauseAnalysisAgent
from agents.recommendation_agent import RecommendationAgent
from agents.report_agent import ExecutiveReportAgent

class TestNeuroTwinAgents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Generate small dataset for testing
        cls.test_df = generate_telemetry_data(num_rows=200)
        
    def test_monitoring_agent_health(self):
        agent = InfrastructureMonitoringAgent()
        health = agent.calculate_system_health(self.test_df)
        self.assertTrue(0.0 <= health <= 100.0)
        
    def test_monitoring_agent_utilization(self):
        agent = InfrastructureMonitoringAgent()
        util = agent.calculate_utilization(self.test_df)
        self.assertIn("CPU Usage", util)
        self.assertIn("Memory Usage", util)
        self.assertIn("Disk Usage", util)
        self.assertTrue(util["CPU Usage"]["average"] > 0)

    def test_monitoring_agent_alerts(self):
        agent = InfrastructureMonitoringAgent()
        alerts = agent.generate_alerts(self.test_df)
        self.assertIsInstance(alerts, list)
        if alerts:
            self.assertIn("server", alerts[0])
            self.assertIn("severity", alerts[0])
            self.assertIn("message", alerts[0])

    def test_prediction_agent_training_and_inference(self):
        agent = FailurePredictionAgent()
        # Train model
        train_result = agent.train(self.test_df)
        self.assertEqual(train_result["status"], "success")
        self.assertIn("accuracy", train_result)
        
        # Test individual inference
        test_features = {
            "CPU Usage": 88.5,
            "Memory Usage": 91.2,
            "Disk Usage": 70.0,
            "Network Usage": 45.2,
            "Response Time": 450.0,
            "API Latency": 120.0,
            "Database Connections": 15,
            "Error Count": 5
        }
        pred = agent.predict_risk(test_features)
        self.assertIn("risk_category", pred)
        self.assertIn("confidence", pred)
        self.assertIn(pred["risk_category"], agent.classes)

    def test_rca_agent_diagnostics(self):
        agent = RootCauseAnalysisAgent()
        # Memory leak symptoms
        leak_row = {
            "Server Name": "prod-app-server-01",
            "Service Name": "Authentication Service",
            "CPU Usage": 85.0,
            "Memory Usage": 95.0,
            "Disk Usage": 60.0,
            "Network Usage": 40.0,
            "Response Time": 400.0,
            "API Latency": 180.0,
            "Database Connections": 10,
            "Error Count": 4
        }
        rca = agent.analyze_root_cause(leak_row)
        self.assertEqual(rca["cause"], "Application Memory Leak")
        self.assertEqual(rca["severity"], "Critical")
        self.assertTrue(len(rca["dependency_chain"]) > 1)
        self.assertIn("API Gateway Manager", rca["affected_services"])

    def test_recommendation_agent(self):
        rca_agent = RootCauseAnalysisAgent()
        rec_agent = RecommendationAgent()
        
        # DB exhaustion symptoms
        db_exhaustion_row = {
            "Server Name": "prod-db-cluster-01",
            "Service Name": "Database Read Replica",
            "CPU Usage": 75.0,
            "Memory Usage": 60.0,
            "Disk Usage": 50.0,
            "Network Usage": 95.0,
            "Response Time": 900.0,
            "API Latency": 550.0,
            "Database Connections": 180,
            "Error Count": 8
        }
        rca = rca_agent.analyze_root_cause(db_exhaustion_row)
        rca["server"] = db_exhaustion_row["Server Name"]
        rca["service"] = db_exhaustion_row["Service Name"]
        
        recs = rec_agent.generate_recommendations(rca)
        self.assertTrue(len(recs) > 0)
        self.assertEqual(recs[0]["priority"], "Critical")
        self.assertIn("Reclaim Idle/Stuck Connections", recs[0]["action"])
        
    def test_report_agent(self):
        report_agent = ExecutiveReportAgent()
        
        mock_util = {
            "CPU Usage": {"current": 45.2, "max": 99.2, "min": 5.4},
            "Memory Usage": {"current": 58.1, "max": 98.4, "min": 25.1}
        }
        mock_alerts = [{
            "timestamp": "2026-06-30 12:00:00",
            "server": "prod-app-server-01",
            "service": "Authentication Service",
            "metric": "Memory Usage",
            "value": 98.4,
            "severity": "Critical",
            "message": "Memory usage critical at 98.4%"
        }]
        mock_preds = [{
            "server": "prod-app-server-01",
            "risk_category": "Critical Risk",
            "confidence": 0.94,
            "primary_metric": "Memory Usage"
        }]
        mock_rca = [{
            "cause": "Application Memory Leak",
            "server": "prod-app-server-01",
            "service": "Authentication Service",
            "confidence": 0.88,
            "explanation": "Memory is exhausted",
            "business_impact": "Severe",
            "dependency_chain": ["Server OS", "JVM Heap"]
        }]
        mock_recs = [{
            "action": "Restart Container",
            "priority": "Critical",
            "recovery_time": "2 minutes",
            "business_impact": "Immediate fix",
            "steps": ["Run command"]
        }]
        
        md_report = report_agent.generate_markdown_report(
            82.5, mock_util, mock_alerts, mock_preds, mock_rca, mock_recs
        )
        self.assertIn("NeuroTwin AI - Executive Infrastructure Intelligence Report", md_report)
        self.assertIn("82.5/100", md_report)
        self.assertIn("Application Memory Leak", md_report)
        
        txt_report = report_agent.generate_plaintext_report(
            82.5, mock_util, mock_alerts, mock_preds, mock_rca, mock_recs
        )
        self.assertNotIn("#", txt_report)
        self.assertIn("NeuroTwin AI", txt_report)

if __name__ == "__main__":
    unittest.main()
