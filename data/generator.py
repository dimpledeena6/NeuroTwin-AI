"""
NeuroTwin AI - Telemetry Data Generator.
Generates realistic multi-variate time-series telemetry data for enterprise infrastructure.
Includes cycles, anomalies (cpu spikes, memory leaks, disk-full events, network outages),
and correlates metrics with severity and service status to build a rich dataset for ML.
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Import configuration
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import SERVERS, SERVICES, ENVIRONMENTS, METRICS_FILE, NUM_ROWS

def generate_telemetry_data(output_path=METRICS_FILE, num_rows=NUM_ROWS):
    print(f"Generating {num_rows} telemetry rows...")
    np.random.seed(42)
    random.seed(42)
    
    # Calculate baseline time
    now = datetime.now()
    time_deltas = [now - timedelta(hours=i) for i in range(num_rows)]
    time_deltas.reverse() # chronologically ascending order
    
    data = []
    
    # Pre-assign servers to environments and representative services
    server_meta = {}
    for server in SERVERS:
        if "prod" in server:
            env = "Production"
        elif "staging" in server:
            env = "Staging"
        else:
            env = "Development"
            
        if "db" in server:
            svc = "Database Read Replica"
        elif "cache" in server:
            svc = "Data Analytics Pipeline"
        elif "gateway" in server:
            svc = "Authentication Service"
        else:
            # randomly pick one from others
            svc = random.choice([s for s in SERVICES if s not in ["Database Read Replica", "Authentication Service"]])
            
        server_meta[server] = {"env": env, "service": svc}

    # States representation to inject systematic anomalies
    # Anomaly types: 0=None, 1=Memory Leak, 2=DB Exhaustion, 3=Disk Full, 4=CPU Spike
    anomaly_state = 0
    anomaly_duration = 0
    anomaly_server = None
    
    for i in range(num_rows):
        timestamp = time_deltas[i]
        
        # Periodic daily workload multiplier (sine wave with 24h cycle)
        hour = timestamp.hour
        cycle_multiplier = 0.6 + 0.4 * np.sin(2 * np.pi * (hour - 8) / 24.0)
        
        # Decide if we enter an anomaly state (1% chance if not in one)
        if anomaly_state == 0 and random.random() < 0.02:
            anomaly_state = random.choice([1, 2, 3, 4])
            anomaly_duration = random.randint(10, 30) # number of rows the anomaly persists
            anomaly_server = random.choice(SERVERS)
            
        # Manage anomaly duration
        if anomaly_duration > 0:
            anomaly_duration -= 1
        else:
            anomaly_state = 0
            anomaly_server = None
            
        # Select a server for this record (cycle through servers to cover all)
        server = SERVERS[i % len(SERVERS)]
        env = server_meta[server]["env"]
        service = server_meta[server]["service"]
        
        # Baseline Metrics
        cpu = float(np.random.normal(35, 10)) * cycle_multiplier
        memory = float(np.random.normal(50, 8))
        disk = float(45.0 + 0.01 * (i % 2000)) # slowly filling up
        network = float(np.random.normal(25, 5)) * cycle_multiplier
        response_time = float(np.random.normal(80, 15)) * cycle_multiplier
        latency = float(np.random.normal(30, 8)) * cycle_multiplier
        db_connections = int(np.random.normal(15, 3)) if "db" in server else int(np.random.normal(5, 1))
        error_count = int(np.random.poisson(0.1))
        
        # Inject Anomaly Logic if this is the active server
        if server == anomaly_server:
            if anomaly_state == 1: # Memory Leak
                # Memory slowly builds up to 98%
                progression = (25 - anomaly_duration) / 25.0
                memory = min(98.0, 50.0 + 48.0 * progression + np.random.normal(0, 1))
                cpu = min(95.0, cpu + 25 * progression)
                response_time = 80.0 + 400.0 * progression + np.random.normal(0, 20)
                latency = 30.0 + 250.0 * progression + np.random.normal(0, 10)
                error_count += int(np.random.poisson(0.8 * progression))
                
            elif anomaly_state == 2: # DB Exhaustion
                if "db" in server:
                    progression = (25 - anomaly_duration) / 25.0
                    db_connections = int(min(200, 20 + 170 * progression + np.random.normal(0, 5)))
                    cpu = min(98.0, cpu + 45.0 * progression)
                    disk = min(95.0, disk + 10.0 * progression)
                    response_time = 80.0 + 800.0 * progression + np.random.normal(0, 50)
                    latency = 30.0 + 500.0 * progression + np.random.normal(0, 30)
                    error_count += int(np.random.poisson(2.5 * progression))
                    
            elif anomaly_state == 3: # Disk Full
                # Disk usage spikes and stays critical
                progression = (25 - anomaly_duration) / 25.0
                disk = min(99.8, 82.0 + 17.8 * progression)
                cpu = min(90.0, cpu + 20 * progression)
                error_count += int(np.random.poisson(1.5 * progression))
                response_time = 80.0 + 150.0 * progression
                
            elif anomaly_state == 4: # CPU Spike / High Load
                progression = (25 - anomaly_duration) / 25.0
                cpu = min(99.5, 75.0 + 24.5 * progression + np.random.normal(0, 2))
                response_time = 80.0 + 200.0 * progression + np.random.normal(0, 20)
                latency = 30.0 + 100.0 * progression
                error_count += int(np.random.poisson(0.5 * progression))
        
        # Enforce physical constraints/caps
        cpu = max(0.5, min(99.9, cpu))
        memory = max(1.0, min(100.0, memory))
        disk = max(1.0, min(100.0, disk))
        network = max(0.1, network)
        response_time = max(5.0, response_time)
        latency = max(2.0, latency)
        db_connections = max(0, db_connections)
        error_count = max(0, error_count)
        
        # Determine Severity and Service Status based on rules
        status = "Active"
        severity = "Info"
        
        # Rules for Status & Severity
        if cpu > 92.0 or memory > 95.0 or disk > 95.0 or response_time > 600.0 or error_count > 8:
            status = "Down"
            severity = "Critical"
        elif cpu > 80.0 or memory > 85.0 or disk > 85.0 or response_time > 350.0 or error_count > 3:
            status = "Degraded"
            severity = "Warning"
        elif cpu > 65.0 or memory > 75.0 or response_time > 200.0 or error_count > 1:
            severity = "Warning"
            status = "Active"
        else:
            status = "Active"
            severity = "Info"
            
        data.append({
            "Timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Server Name": server,
            "Service Name": service,
            "CPU Usage": round(cpu, 2),
            "Memory Usage": round(memory, 2),
            "Disk Usage": round(disk, 2),
            "Network Usage": round(network, 2),
            "Response Time": round(response_time, 2),
            "API Latency": round(latency, 2),
            "Database Connections": int(db_connections),
            "Error Count": int(error_count),
            "Service Status": status,
            "Environment": env,
            "Severity": severity
        })
        
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    print(f"Dataset successfully created and saved to {output_path}")
    return df

if __name__ == "__main__":
    generate_telemetry_data()
