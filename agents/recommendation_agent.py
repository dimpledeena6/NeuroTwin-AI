"""
NeuroTwin AI - Recommendation Agent.
Translates root cause diagnostics into prioritized, actionable operations runbooks,
estimating recovery effort (time) and business impact.
"""

from typing import Dict, List, Any
from utils.logger import logger

class RecommendationAgent:
    def __init__(self):
        pass

    def generate_recommendations(self, rca_report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generates structured corrective recommendations based on the diagnosed root cause.
        """
        try:
            if not rca_report or not isinstance(rca_report, dict):
                logger.warning("Empty or invalid RCA report passed to Recommendation Agent. Generating default checklist.")
                rca_report = {}

            cause = rca_report.get("cause", "Normal Operation")
            severity = rca_report.get("severity", "Info")
            server = rca_report.get("server", "Target Server")
            service = rca_report.get("service", "Target Service")

            if cause == "Normal Operation":
                return [
                    {
                        "action": "Maintain routine cluster health checks",
                        "priority": "Low",
                        "recovery_time": "None",
                        "business_impact": "None. System performing normally.",
                        "steps": [
                            "Keep monitoring active telemetry streams.",
                            "Perform schedule backups."
                        ]
                    }
                ]

            recommendations = []

            if cause == "Application Memory Leak":
                recommendations = [
                    {
                        "action": "Graceful Restart of Application Container",
                        "priority": "Critical" if severity == "Critical" else "High",
                        "recovery_time": "2 minutes",
                        "business_impact": "Resolves immediate memory exhaustion. Brief 5-10 second routing blip.",
                        "steps": [
                            f"Initiate rolling restart for '{service}' on server '{server}'.",
                            "Verify routing health is restored via reverse proxy check."
                        ]
                    },
                    {
                        "action": "Dump JVM/Python Memory Heap for Profiling",
                        "priority": "High",
                        "recovery_time": "5 minutes",
                        "business_impact": "Creates diagnostic artifact to find leak. Performance impact during dump (1-2s freeze).",
                        "steps": [
                            f"Run 'jmap -dump:live,format=b,file=/tmp/heap.hprof' or python 'tracemalloc' profile dump on '{server}'.",
                            "Archive artifact to the diagnostics bucket for offline analysis."
                        ]
                    },
                    {
                        "action": "Review Cache Eviction Configurations",
                        "priority": "Medium",
                        "recovery_time": "30 minutes",
                        "business_impact": "Prevents recurrence of cache memory exhaustion without code changes.",
                        "steps": [
                            f"Check '{service}' properties for cache sizing.",
                            "Reduce 'max-entries' or set strict 'Time-to-Live' (TTL) on cached entities."
                        ]
                    }
                ]
                
            elif cause == "Database Connection Exhaustion":
                recommendations = [
                    {
                        "action": "Reclaim Idle/Stuck Connections",
                        "priority": "Critical",
                        "recovery_time": "3 minutes",
                        "business_impact": "Frees connection slots immediately, allowing blocked threads to resolve.",
                        "steps": [
                            "Run database admin query to list long-running idle connections.",
                            "Issue pg_terminate_backend() or equivalent SQL statements for sessions idle > 5 mins."
                        ]
                    },
                    {
                        "action": "Increase Connection Pool Limits",
                        "priority": "High",
                        "recovery_time": "10 minutes",
                        "business_impact": "Provides headroom. Risk of database server CPU/Memory exhaustion if limit is set too high.",
                        "steps": [
                            f"Increase max connection settings in '{service}' properties by 30%.",
                            "Adjust DB Server max_connections limit if required, followed by configuration reload."
                        ]
                    },
                    {
                        "action": "Implement API Rate Limiting & Query Caching",
                        "priority": "Medium",
                        "recovery_time": "20 minutes",
                        "business_impact": "Throttles duplicate high-cost report queries at the ingress gateway.",
                        "steps": [
                            "Activate API Gateway rate limits for database-heavy endpoints.",
                            "Enable Redis caching for slow, read-only queries (e.g. catalog searches)."
                        ]
                    }
                ]
                
            elif cause == "Disk Partition Saturation":
                recommendations = [
                    {
                        "action": "Execute Log Rotation and Cleanup",
                        "priority": "Critical",
                        "recovery_time": "5 minutes",
                        "business_impact": "Instantly recovers disk space to restore writing capability. No impact to running apps.",
                        "steps": [
                            f"Trigger logrotate script on '{server}' to compress and archive historical logs.",
                            "Search /var/log and clear aborted core dumps, compressed .gz logs older than 7 days, or Docker container logs."
                        ]
                    },
                    {
                        "action": "Clean Up Orphaned Docker Layers & Cache",
                        "priority": "High",
                        "recovery_time": "8 minutes",
                        "business_impact": "Reclaims unused build caches and stopped container volumes safely.",
                        "steps": [
                            f"Run 'docker system prune -a --volumes' on '{server}'.",
                            "Check and empty temporary packages: 'apt-get clean' or 'yum clean all'."
                        ]
                    },
                    {
                        "action": "Expand Volume Storage Capacity",
                        "priority": "Medium",
                        "recovery_time": "15 minutes",
                        "business_impact": "Permanently solves disk storage limit. Zero downtime for modern Cloud volumes.",
                        "steps": [
                            "Increase the storage volume size in cloud console / storage system by 50GB.",
                            f"Run 'growpart' and 'resize2fs' (or 'xfs_growfs') on server '{server}' to expand partition online."
                        ]
                    }
                ]
                
            elif cause == "CPU Resource Saturation (Compute Bound)":
                recommendations = [
                    {
                        "action": "Horizontal Scaling (Scale Out)",
                        "priority": "High",
                        "recovery_time": "8 minutes",
                        "business_impact": "Distributes processing load across multiple server instances.",
                        "steps": [
                            f"Spin up 2 additional replicas of '{service}' in the active cluster.",
                            "Verify load balancer is registering and sending traffic to new nodes."
                        ]
                    },
                    {
                        "action": "Implement Request Rate Limiting / Shedding",
                        "priority": "High",
                        "recovery_time": "2 minutes",
                        "business_impact": "Protects the service from total crash. Temporarily returns 429 to non-critical clients.",
                        "steps": [
                            "Activate concurrency limits at the ingress load balancer.",
                            "Enable request shedding for low-priority report endpoints."
                        ]
                    },
                    {
                        "action": "Code Profile & Hot-Path Optimization",
                        "priority": "Medium",
                        "recovery_time": "2 hours",
                        "business_impact": "Reduces computation overhead per request. Long-term structural fix.",
                        "steps": [
                            "Attach profiling agent to inspect cpu cycles.",
                            "Optimize expensive loops, SQL joins, or convert cryptographic checks to async queues."
                        ]
                    }
                ]
                
            elif cause == "Network Path Congestion / Ingress Throttling":
                recommendations = [
                    {
                        "action": "Verify VPC Routing Tables & Transit Gateways",
                        "priority": "High",
                        "recovery_time": "15 minutes",
                        "business_impact": "Resolves network black holes and routing loops causing packet drops.",
                        "steps": [
                            f"Trace path from ingress edge node to server '{server}'.",
                            "Check for security group rules or network ACLs throttling traffic."
                        ]
                    },
                    {
                        "action": "Enable Content Delivery Network (CDN) Caching",
                        "priority": "Medium",
                        "recovery_time": "20 minutes",
                        "business_impact": "Drastically decreases inbound bandwidth to backend servers for static assets.",
                        "steps": [
                            "Verify CDN cache rules are active.",
                            "Cache static responses, images, and Javascript assets at the edge locations."
                        ]
                    }
                ]
                
            elif cause == "Downstream Microservice Dependency Failure":
                recommendations = [
                    {
                        "action": "Trip Service Circuit Breakers",
                        "priority": "Critical",
                        "recovery_time": "1 minute",
                        "business_impact": "Stops sending traffic to failed downstream service. Returns cached fallback data.",
                        "steps": [
                            f"Open the circuit breaker on service '{service}' for downstream calls.",
                            "Deploy local mock/fallback cache response for impacted routes."
                        ]
                    },
                    {
                        "action": "Failover to Backup Region / Availability Zone",
                        "priority": "High",
                        "recovery_time": "5 minutes",
                        "business_impact": "Bypasses regional provider outage. Minor routing delay during DNS propagation.",
                        "steps": [
                            "Redirect downstream endpoint configuration to the disaster recovery region.",
                            "Monitor connection handshake latency on the secondary region."
                        ]
                    }
                ]
            else:
                # Fallback general recommendation
                recommendations = [
                    {
                        "action": f"Investigate Log Files on {server}",
                        "priority": "High",
                        "recovery_time": "15 minutes",
                        "business_impact": "Discovers specific application exceptions.",
                        "steps": [
                            f"SSH into server '{server}'.",
                            f"Tail logs for service '{service}': 'journalctl -u {service} -n 100 --no-pager'."
                        ]
                    }
                ]

            # Prioritize list
            priority_map = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
            recommendations.sort(key=lambda x: priority_map.get(x["priority"], 4))
            return recommendations
        except Exception as e:
            logger.error(f"Error compiling recommendations checklist: {e}", exc_info=True)
            return [
                {
                    "action": "Investigate SRE Alert Logs",
                    "priority": "High",
                    "recovery_time": "10 minutes",
                    "business_impact": "Restores visibility of alerts system.",
                    "steps": [
                        "Check logs/platform.log for exceptions.",
                        "Confirm core microservice nodes are reachable."
                    ]
                }
            ]
