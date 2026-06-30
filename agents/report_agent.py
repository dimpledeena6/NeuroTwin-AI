"""
NeuroTwin AI - Executive Report Agent.
Compiles platform status, incident timelines, diagnostic reasoning, and recovery plans
into downloadable, professionally structured Markdown and plain-text executive reports.
"""

from typing import Dict, List, Any
from datetime import datetime
from utils.logger import logger

class ExecutiveReportAgent:
    def __init__(self):
        pass

    def generate_markdown_report(self, 
                                 system_health: float, 
                                 utilization: Dict[str, Any], 
                                 active_alerts: List[Dict[str, Any]], 
                                 predictions: List[Dict[str, Any]], 
                                 rca_reports: List[Dict[str, Any]], 
                                 recommendations: List[Dict[str, Any]]) -> str:
        """
        Generates a comprehensive executive report in Markdown format.
        """
        try:
            # Type guards
            system_health = float(system_health) if system_health is not None else 100.0
            utilization = utilization if isinstance(utilization, dict) else {}
            active_alerts = active_alerts if isinstance(active_alerts, list) else []
            predictions = predictions if isinstance(predictions, list) else []
            rca_reports = rca_reports if isinstance(rca_reports, list) else []
            recommendations = recommendations if isinstance(recommendations, list) else []

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Determine overall state
            if system_health >= 90:
                status_text = "🟢 HEALTHY"
                executive_desc = "The enterprise digital twin platform is operating within normal SLA parameters. Resource utilisation is balanced, and no critical incidents are currently pending action."
            elif system_health >= 70:
                status_text = "🟡 DEGRADED"
                executive_desc = "The platform is experiencing minor degradation. One or more servers are showing elevated resource usage or warnings. Failure prediction models recommend proactive resizing."
            else:
                status_text = "🔴 CRITICAL FAILURE RISK"
                executive_desc = "IMMEDIATE ATTENTION REQUIRED. System health has dropped below thresholds. Critical service outages or resource saturation events are occurring. Root cause diagnostics have triggered automated runbooks."

            # Active Alerts Section
            alerts_md = ""
            if not active_alerts:
                alerts_md = "*No active alerts registered in the current cycle.*\n"
            else:
                alerts_md = "| Time | Server | Service | Metric | Severity | Description |\n"
                alerts_md += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
                for alert in active_alerts:
                    if not isinstance(alert, dict):
                        continue
                    severity_emoji = "🚨" if alert.get('severity') == "Critical" else "⚠️"
                    alerts_md += f"| {alert.get('timestamp', 'N/A')} | {alert.get('server', 'N/A')} | {alert.get('service', 'N/A')} | {alert.get('metric', 'N/A')} | {severity_emoji} {alert.get('severity', 'N/A')} | {alert.get('message', 'N/A')} |\n"

            # Predictions Section
            predictions_md = ""
            critical_risk_count = 0
            high_risk_count = 0
            
            if not predictions:
                predictions_md = "*No predictive risk records evaluated in this cycle.*\n"
            else:
                predictions_md = "| Server | Predicted Risk | Confidence | Primary Stressor |\n"
                predictions_md += "| :--- | :--- | :--- | :--- |\n"
                for pred in predictions:
                    if not isinstance(pred, dict):
                        continue
                    risk_cat = pred.get("risk_category", "Low Risk")
                    if "Critical" in risk_cat:
                        critical_risk_count += 1
                    elif "High" in risk_cat:
                        high_risk_count += 1
                        
                    confidence = f"{pred.get('confidence', 0.0) * 100:.1f}%"
                    primary = pred.get("primary_metric", "N/A")
                    predictions_md += f"| {pred.get('server', 'Unknown')} | **{risk_cat}** | {confidence} | {primary} |\n"

            # Root Cause Analysis Section
            rca_md = ""
            if not rca_reports:
                rca_md = "*No root cause analysis events currently triggered.*\n"
            else:
                for rca in rca_reports:
                    if not isinstance(rca, dict):
                        continue
                    rca_md += f"### 🔍 Diagnostic: {rca.get('cause', 'Unknown Fault')} ({rca.get('server', 'Server')})\n"
                    rca_md += f"- **Service Affected**: `{rca.get('service', 'Service')}`\n"
                    rca_md += f"- **Diagnostic Confidence**: `{rca.get('confidence', 0.0) * 100:.1f}%`\n"
                    rca_md += f"- **Explanation**: {rca.get('explanation', 'No explanation provided.')}\n"
                    rca_md += f"- **Business Impact**: *{rca.get('business_impact', 'Unknown')}*\n"
                    
                    chain_str = " ➔ ".join([f"`{node}`" for node in rca.get('dependency_chain', [])])
                    rca_md += f"- **Dependency Chain**: {chain_str}\n\n"

            # Recommendations Section
            recs_md = ""
            if not recommendations:
                recs_md = "*No recommendations generated in this cycle.*\n"
            else:
                recs_md = "| Action | Priority | Recovery Time | Business Impact | Key Step |\n"
                recs_md += "| :--- | :--- | :--- | :--- | :--- |\n"
                for rec in recommendations:
                    if not isinstance(rec, dict):
                        continue
                    priority_emoji = "🔴" if rec.get('priority') == "Critical" else ("🟠" if rec.get('priority') == "High" else "🟡")
                    steps = rec.get('steps', [])
                    step_one = steps[0] if isinstance(steps, list) and steps else "Follow SOP"
                    recs_md += f"| **{rec.get('action', 'N/A')}** | {priority_emoji} {rec.get('priority', 'N/A')} | {rec.get('recovery_time', 'N/A')} | {rec.get('business_impact', 'N/A')} | *{step_one}* |\n"

            # System Metrics Breakdown
            metrics_md = "| Metric | Current Avg | Max Peak | Min Low | Status |\n"
            metrics_md += "| :--- | :--- | :--- | :--- | :--- |\n"
            for key, val in utilization.items():
                if not isinstance(val, dict):
                    continue
                current_val = val.get("current", 0.0)
                max_val = val.get("max", 0.0)
                min_val = val.get("min", 0.0)
                
                # Determine units based on metric name
                if "Usage" in key or "Memory" in key or "CPU" in key or "Disk" in key:
                    unit = "%"
                elif "Time" in key or "Latency" in key:
                    unit = " ms"
                elif "Connections" in key or "Count" in key:
                    unit = ""
                else:
                    unit = ""
                    
                status_flag = "⚠️ Elevated" if (key == "CPU Usage" and current_val > 75) or (key == "Memory Usage" and current_val > 80) or (key == "Response Time" and current_val > 300) else "🟢 Safe"
                metrics_md += f"| {key} | {current_val:.2f}{unit} | {max_val:.2f}{unit} | {min_val:.2f}{unit} | {status_flag} |\n"

            # Report Template Assembly
            report = f"""# NeuroTwin AI - Executive Infrastructure Intelligence Report

**Generated on**: {now_str}
**Global Platform Status**: {status_text} (Health Index: **{system_health}/100**)

---

## 1. Executive Summary
{executive_desc}
- **Active Operational Alerts**: {len(active_alerts)}
- **ML Failure Predictions**: {critical_risk_count} Critical, {high_risk_count} High Risk servers identified.

---

## 2. Infrastructure Utilization Review
{metrics_md}

---

## 3. Active Incident Alerts
{alerts_md}

---

## 4. Predictive Failure Analysis (Scikit-Learn Classifier)
{predictions_md}

---

## 5. Root Cause Analysis (RCA) Diagnostics
{rca_md}

---

## 6. Actionable Recovery Plan (Prioritized)
{recs_md}

---
*Report compiled automatically by the NeuroTwin AI Executive Agent. Confidential - For Internal Enterprise Use Only.*
"""
            return report
        except Exception as e:
            logger.error(f"Error compiling Executive Markdown report: {e}", exc_info=True)
            return f"# Executive Report Compilation Outage\nFailed to generate report: {e}"

    def generate_plaintext_report(self, 
                                  system_health: float, 
                                  utilization: Dict[str, Any], 
                                  active_alerts: List[Dict[str, Any]], 
                                  predictions: List[Dict[str, Any]], 
                                  rca_reports: List[Dict[str, Any]], 
                                  recommendations: List[Dict[str, Any]]) -> str:
        """
        Generates a plain-text version of the executive report for legacy email clients or pagers.
        """
        try:
            markdown_content = self.generate_markdown_report(
                system_health, utilization, active_alerts, predictions, rca_reports, recommendations
            )
            
            # Clean markdown symbols for raw text readability
            clean_text = markdown_content.replace("#", "")
            clean_text = clean_text.replace("---", "==================================================")
            clean_text = clean_text.replace("**", "")
            clean_text = clean_text.replace("`", "")
            clean_text = clean_text.replace("| :--- | :--- | :--- | :--- | :--- | :--- |", "")
            clean_text = clean_text.replace("| :--- | :--- | :--- | :--- | :--- |", "")
            clean_text = clean_text.replace("| :--- | :--- | :--- | :--- |", "")
            
            return clean_text
        except Exception as e:
            logger.error(f"Error compiling plain text report: {e}", exc_info=True)
            return f"Executive Report Compilation Outage: {e}"
