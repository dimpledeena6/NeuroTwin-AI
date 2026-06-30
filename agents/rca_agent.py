"""
NeuroTwin AI - Root Cause Analysis (RCA) Agent.
Maintains a local rule-based reasoning engine to trace infrastructure faults,
construct dependency chains, calculate diagnostic confidence, and assess business impacts.
"""

from typing import Dict, Any, List
import os
import sys
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DEFAULT_THRESHOLDS
from utils.logger import logger

class RootCauseAnalysisAgent:
    def __init__(self, thresholds: Dict[str, float] = None):
        self.thresholds = thresholds or DEFAULT_THRESHOLDS

    def analyze_root_cause(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs the rule-based reasoning engine on a given server metrics record.
        Returns a detailed diagnostic payload.
        """
        try:
            if not row or not isinstance(row, dict):
                return self._default_healthy_response("unknown-server", "unknown-service")

            cpu = float(row.get("CPU Usage", 0.0))
            memory = float(row.get("Memory Usage", 0.0))
            disk = float(row.get("Disk Usage", 0.0))
            network = float(row.get("Network Usage", 0.0))
            response_time = float(row.get("Response Time", 0.0))
            latency = float(row.get("API Latency", 0.0))
            db_conn = int(row.get("Database Connections", 0))
            errors = int(row.get("Error Count", 0))
            server = row.get("Server Name", "unknown-server")
            service = row.get("Service Name", "unknown-service")
            
            # Analyze metrics
            is_cpu_high = cpu > self.thresholds.get("cpu_warning", 80.0)
            is_mem_high = memory > self.thresholds.get("mem_warning", 85.0)
            is_disk_high = disk > self.thresholds.get("disk_warning", 85.0)
            is_latency_high = latency > self.thresholds.get("latency_warning", 400.0)
            is_rt_high = response_time > 300.0
            is_db_conn_high = db_conn > 120 if "db" in server else db_conn > 25
            is_errors_high = errors > self.thresholds.get("error_warning", 5.0)
            
            cause = "Normal Operation"
            explanation = "All metrics are within acceptable historical operating parameters."
            confidence = 0.95
            dependency_chain = [f"Server: {server}", f"Service: {service}"]
            affected_services = [service]
            business_impact = "None. System is operating within SLA bounds."
            severity = "Info"

            # Diagnostic Rules
            if is_mem_high and is_cpu_high and is_rt_high:
                cause = "Application Memory Leak"
                explanation = (
                    f"Memory usage on {server} is at {memory}%, triggering frequent garbage collection cycles "
                    f"which spike CPU ({cpu}%) and cascade to high response times ({response_time}ms). "
                    f"This indicates heap memory starvation, likely from unreleased cache handles or object references."
                )
                confidence = 0.88
                dependency_chain = [
                    f"Server OS Memory Page Pool ({server})",
                    f"JVM/Runtime Heap Memory (Service: {service})",
                    f"API Controller Gateway (Latency: {latency}ms)",
                    "End-User Consumer Interface"
                ]
                affected_services = [service, "API Gateway Manager", "Frontend Web Portal"]
                business_impact = "High. Checkout transactions are delayed, leading to user cart abandonment."
                severity = "Critical" if memory > 92 else "Warning"
                
            elif is_db_conn_high and (is_rt_high or is_latency_high):
                cause = "Database Connection Exhaustion"
                explanation = (
                    f"Database connections on {server} have spiked to {db_conn}. This exceeds safe active connection limits, "
                    f"stalling queries and causing upstream response latency to climb to {response_time}ms. "
                    f"Likely caused by unclosed SQL sessions or a massive influx of un-cached report queries."
                )
                confidence = 0.92
                dependency_chain = [
                    f"PostgreSQL/MySQL Connection Pool ({server})",
                    f"Database Adapter Thread Locks (Service: {service})",
                    "Upstream Orchestrator Microservice",
                    "Client-Facing Web API"
                ]
                affected_services = [service, "Inventory Search Service", "Payment Gateway Service"]
                business_impact = "Critical. Customer transaction verification database is timed out. Writes are failing."
                severity = "Critical"
                
            elif is_disk_high:
                cause = "Disk Partition Saturation"
                explanation = (
                    f"Disk utilization on {server} is critical at {disk}%. "
                    f"The operating system is unable to write application logs, temporary databases, or spool files, "
                    f"triggering immediate read/write system exceptions and error rates of {errors}/min."
                )
                confidence = 0.95
                dependency_chain = [
                    f"Physical Storage Mount Point /var/log ({server})",
                    f"Application Logger Append Streams (Service: {service})",
                    f"Application Node Health Status (Status: Degraded)"
                ]
                affected_services = [service, "Logging Daemon", "System Metrics Collector"]
                business_impact = "High. Loss of observability logs. Secondary failure risk for database writes."
                severity = "Critical" if disk > 92 else "Warning"
                
            elif is_cpu_high and is_rt_high and not is_mem_high:
                cause = "CPU Resource Saturation (Compute Bound)"
                explanation = (
                    f"CPU utilization on {server} is saturated at {cpu}%, while memory is safe at {memory}%. "
                    f"Thread queueing is occurring, which has delayed request processing times to {response_time}ms. "
                    f"This points to intensive algorithms, large report generation, or cryptographic operations."
                )
                confidence = 0.85
                dependency_chain = [
                    f"Server CPU Core Scheduler ({server})",
                    f"Application Process Core Bindings (Service: {service})",
                    f"API Ingress Gateway Route Manager"
                ]
                affected_services = [service, "Data Analytics Pipeline", "User Profile Service"]
                business_impact = "Medium. Reduced throughput capacity. Users experiencing slow load times."
                severity = "Warning"
                
            elif is_latency_high and is_rt_high and not is_cpu_high and not is_mem_high:
                cause = "Network Path Congestion / Ingress Throttling"
                explanation = (
                    f"API latency ({latency}ms) and response times ({response_time}ms) are high, but CPU ({cpu}%) "
                    f"and Memory ({memory}%) are completely normal. This indicates network link saturation, "
                    f"DNS lookup latency, or a routing loop inside the virtual private cloud (VPC)."
                )
                confidence = 0.78
                dependency_chain = [
                    f"Virtual Network Interface Card (vNIC) ({server})",
                    "Ingress Routing Table / Transit Gateway",
                    "Reverse Proxy Edge Node",
                    f"Client Connection Endpoint (Service: {service})"
                ]
                affected_services = [service, "Authentication Service", "Notification Dispatcher"]
                business_impact = "Medium. API timeouts reported in staging and production outer boundary networks."
                severity = "Warning"
                
            elif is_errors_high and not is_cpu_high and not is_mem_high:
                cause = "Downstream Microservice Dependency Failure"
                explanation = (
                    f"The system has detected an error spike ({errors} errors/min) on {server} without resource saturation. "
                    f"This represents logical code errors, database deadlock exceptions, or failure in a downstream HTTP call."
                )
                confidence = 0.80
                dependency_chain = [
                    f"Downstream REST/gRPC Endpoint Target",
                    f"Application Class Exception Handler (Service: {service})",
                    f"Client Alert Dispatcher (Server: {server})"
                ]
                affected_services = [service, "Notification Dispatcher", "Payment Gateway Service"]
                business_impact = "High. Critical transactions are failing and returning 5xx status codes to consumers."
                severity = "Critical" if errors > 15 else "Warning"

            return {
                "cause": cause,
                "explanation": explanation,
                "confidence": confidence,
                "dependency_chain": dependency_chain,
                "affected_services": affected_services,
                "business_impact": business_impact,
                "severity": severity
            }
        except Exception as e:
            logger.error(f"Error executing root cause analysis: {e}", exc_info=True)
            return self._default_healthy_response(
                row.get("Server Name", "unknown-server") if isinstance(row, dict) else "unknown-server",
                row.get("Service Name", "unknown-service") if isinstance(row, dict) else "unknown-service"
            )

    def _default_healthy_response(self, server: str, service: str) -> Dict[str, Any]:
        return {
            "cause": "Normal Operation",
            "explanation": "All metrics are within acceptable historical operating parameters.",
            "confidence": 0.95,
            "dependency_chain": [f"Server: {server}", f"Service: {service}"],
            "affected_services": [service],
            "business_impact": "None. System is operating within SLA bounds.",
            "severity": "Info"
        }
        
    def batch_rca(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Analyzes a batch of anomalous logs, returning detailed diagnostics."""
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                return []
                
            anomalous_rows = df[df["Severity"].isin(["Warning", "Critical"])].sort_values("Timestamp", ascending=False)
            
            rca_reports = []
            for _, row in anomalous_rows.iterrows():
                metric_dict = row.to_dict()
                analysis = self.analyze_root_cause(metric_dict)
                analysis["timestamp"] = row.get("Timestamp", "")
                analysis["server"] = row.get("Server Name", "")
                analysis["service"] = row.get("Service Name", "")
                analysis["metrics"] = {
                    "cpu": row.get("CPU Usage", 0.0),
                    "mem": row.get("Memory Usage", 0.0),
                    "disk": row.get("Disk Usage", 0.0),
                    "errors": row.get("Error Count", 0.0),
                    "resp_time": row.get("Response Time", 0.0)
                }
                rca_reports.append(analysis)
                
            return rca_reports
        except Exception as e:
            logger.error(f"Error processing batch root cause analysis: {e}", exc_info=True)
            return []
