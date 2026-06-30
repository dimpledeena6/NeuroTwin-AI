"""
NeuroTwin AI - Infrastructure Monitoring Agent.
Responsible for reading metrics, computing health indexes, detecting statistical anomalies,
and generating system-wide operational alerts.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DEFAULT_THRESHOLDS
from utils.logger import logger

class InfrastructureMonitoringAgent:
    def __init__(self, thresholds: Dict[str, float] = None):
        self.thresholds = thresholds or DEFAULT_THRESHOLDS

    def calculate_system_health(self, df: pd.DataFrame) -> float:
        """
        Calculates a global system health score (0-100) based on recent metrics.
        Higher resource usage, error rates, and degraded services decrease the score.
        """
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                return 100.0

            # Focus on the most recent state (e.g., last record per server)
            recent_records = df.sort_values("Timestamp").groupby("Server Name").last()
            
            penalties = 0.0
            server_count = len(recent_records)
            
            if server_count == 0:
                return 100.0
                
            for _, row in recent_records.iterrows():
                # CPU penalty
                cpu = float(row.get("CPU Usage", 0.0))
                if cpu > self.thresholds.get("cpu_critical", 90.0):
                    penalties += 20.0
                elif cpu > self.thresholds.get("cpu_warning", 80.0):
                    penalties += 8.0
                elif cpu > 50.0:
                    penalties += (cpu - 50.0) * 0.1 # Small penalty for moderate usage
                    
                # Memory penalty
                mem = float(row.get("Memory Usage", 0.0))
                if mem > self.thresholds.get("mem_critical", 95.0):
                    penalties += 20.0
                elif mem > self.thresholds.get("mem_warning", 85.0):
                    penalties += 8.0
                elif mem > 60.0:
                    penalties += (mem - 60.0) * 0.1
                    
                # Disk penalty
                disk = float(row.get("Disk Usage", 0.0))
                if disk > self.thresholds.get("disk_critical", 92.0):
                    penalties += 15.0
                elif disk > self.thresholds.get("disk_warning", 85.0):
                    penalties += 6.0
                    
                # Error penalty
                errors = float(row.get("Error Count", 0.0))
                if errors > self.thresholds.get("error_critical", 15.0):
                    penalties += 25.0
                elif errors > self.thresholds.get("error_warning", 5.0):
                    penalties += 12.0
                elif errors > 0:
                    penalties += errors * 2.0
                    
                # Service Status penalty
                status = row.get("Service Status", "Active")
                if status == "Down":
                    penalties += 35.0
                elif status == "Degraded":
                    penalties += 15.0

            # Normalize penalties across servers and subtract from 100
            avg_penalty = penalties / server_count
            health_score = max(0.0, min(100.0, 100.0 - avg_penalty))
            return round(health_score, 2)
        except Exception as e:
            logger.error(f"Error calculating system health: {e}", exc_info=True)
            return 100.0

    def calculate_utilization(self, df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
        """
        Calculates utilization metrics (current, average, max) for CPU, Memory, Disk, and Network.
        """
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                return {}

            recent_df = df.sort_values("Timestamp").groupby("Server Name").last()
            
            metrics = ["CPU Usage", "Memory Usage", "Disk Usage", "Network Usage", "Response Time"]
            results = {}
            
            for metric in metrics:
                if metric in df.columns:
                    results[metric] = {
                        "current": float(recent_df[metric].mean()) if not recent_df.empty else 0.0,
                        "average": float(df[metric].mean()),
                        "max": float(df[metric].max()),
                        "min": float(df[metric].min())
                    }
            return results
        except Exception as e:
            logger.error(f"Error calculating utilization metrics: {e}", exc_info=True)
            return {}

    def detect_anomalies(self, df: pd.DataFrame, z_threshold: float = 2.5) -> pd.DataFrame:
        """
        Detects anomalies using a statistical Z-score method.
        Compares response time and error count against historical means.
        """
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty or len(df) < 5:
                df_copy = df.copy() if df is not None else pd.DataFrame()
                df_copy["Is Anomaly"] = False
                df_copy["Anomaly Score"] = 0.0
                return df_copy

            df_copy = df.copy().sort_values("Timestamp")
            
            # Calculate mean and standard deviation per server/service for response times
            grouped = df_copy.groupby("Server Name")
            
            anomalies_flag = pd.Series(False, index=df_copy.index)
            scores = pd.Series(0.0, index=df_copy.index)
            
            for name, group in grouped:
                if len(group) < 3:
                    continue
                
                # Response time Z-score
                rt_mean = group["Response Time"].mean()
                rt_std = group["Response Time"].std()
                
                if rt_std > 0.01:
                    rt_z = (group["Response Time"] - rt_mean) / rt_std
                    # Update series
                    anomalies_flag.update((rt_z.abs() > z_threshold))
                    scores.update(rt_z.abs())
                    
                # Error spike check (absolute trigger)
                err_mean = group["Error Count"].mean()
                err_std = group["Error Count"].std()
                if err_std > 0.01:
                    err_z = (group["Error Count"] - err_mean) / err_std
                    anomalies_flag.update((err_z.abs() > z_threshold) | (group["Error Count"] > self.thresholds.get("error_warning", 5.0)))
                    scores.update(np.maximum(scores.loc[group.index], err_z.abs()))

            df_copy["Is Anomaly"] = anomalies_flag
            df_copy["Anomaly Score"] = scores.round(2)
            return df_copy
        except Exception as e:
            logger.error(f"Error executing statistical anomaly detection: {e}", exc_info=True)
            df_copy = df.copy() if df is not None else pd.DataFrame()
            df_copy["Is Anomaly"] = False
            df_copy["Anomaly Score"] = 0.0
            return df_copy

    def generate_alerts(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Generates operational alerts by checking the latest telemetry record for each server.
        """
        try:
            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                return []

            latest_records = df.sort_values("Timestamp").groupby("Server Name").last().reset_index()
            alerts = []

            for _, row in latest_records.iterrows():
                server = row["Server Name"]
                service = row.get("Service Name", "Unknown Service")
                timestamp = row["Timestamp"]
                
                # CPU check
                cpu = float(row.get("CPU Usage", 0.0))
                if cpu > self.thresholds.get("cpu_critical", 90.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "CPU Usage",
                        "value": cpu,
                        "severity": "Critical",
                        "message": f"CPU usage critical at {cpu}% (threshold: {self.thresholds.get('cpu_critical')}%)"
                    })
                elif cpu > self.thresholds.get("cpu_warning", 80.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "CPU Usage",
                        "value": cpu,
                        "severity": "Warning",
                        "message": f"CPU usage elevated at {cpu}% (threshold: {self.thresholds.get('cpu_warning')}%)"
                    })

                # Memory check
                mem = float(row.get("Memory Usage", 0.0))
                if mem > self.thresholds.get("mem_critical", 95.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Memory Usage",
                        "value": mem,
                        "severity": "Critical",
                        "message": f"Memory usage critical at {mem}% (threshold: {self.thresholds.get('mem_critical')}%)"
                    })
                elif mem > self.thresholds.get("mem_warning", 85.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Memory Usage",
                        "value": mem,
                        "severity": "Warning",
                        "message": f"Memory usage elevated at {mem}% (threshold: {self.thresholds.get('mem_warning')}%)"
                    })

                # Disk check
                disk = float(row.get("Disk Usage", 0.0))
                if disk > self.thresholds.get("disk_critical", 92.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Disk Usage",
                        "value": disk,
                        "severity": "Critical",
                        "message": f"Disk space critical at {disk}% (threshold: {self.thresholds.get('disk_critical')}%)"
                    })
                elif disk > self.thresholds.get("disk_warning", 85.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Disk Usage",
                        "value": disk,
                        "severity": "Warning",
                        "message": f"Disk space warning at {disk}% (threshold: {self.thresholds.get('disk_warning')}%)"
                    })

                # Error Count check
                errors = float(row.get("Error Count", 0.0))
                if errors > self.thresholds.get("error_critical", 15.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Error Count",
                        "value": errors,
                        "severity": "Critical",
                        "message": f"High error rate: {errors} errors/min (threshold: {self.thresholds.get('error_critical')})"
                    })
                elif errors > self.thresholds.get("error_warning", 5.0):
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Error Count",
                        "value": errors,
                        "severity": "Warning",
                        "message": f"Elevated error rate: {errors} errors/min (threshold: {self.thresholds.get('error_warning')})"
                    })

                # Service Status check
                status = row.get("Service Status", "Active")
                if status == "Down":
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Service Status",
                        "value": status,
                        "severity": "Critical",
                        "message": f"Service offline: Service {service} on server {server} is Down"
                    })
                elif status == "Degraded":
                    alerts.append({
                        "timestamp": timestamp,
                        "server": server,
                        "service": service,
                        "metric": "Service Status",
                        "value": status,
                        "severity": "Warning",
                        "message": f"Service degraded: Service {service} on server {server} is Degraded"
                    })

            # Sort alerts so Critical comes first, then Warning
            alerts.sort(key=lambda x: (0 if x["severity"] == "Critical" else 1, x["timestamp"]), reverse=False)
            return alerts
        except Exception as e:
            logger.error(f"Error generating system alerts: {e}", exc_info=True)
            return []
