from pathlib import Path
import json
import requests
import socket
import os
# =====================================
# LOAD REPORTS
# =====================================

BASE_PATH=Path(__file__).resolve().parent
reports_dir = BASE_PATH/"reports"
BACKEND_URL=os.getenv("BACKEND_URL","http://localhost:8000")


report_files = sorted( reports_dir.glob("report_*.json"), key=lambda f: f.stat().st_mtime)

if not report_files:
    print("No reports found.")
    exit()

latest_file = report_files[-1]

with open(latest_file) as file:
    report = json.load(file)

old_report = None
if len(report_files) > 1:

    with open(report_files[-2]) as file:
        old_report = json.load(file)

alerts = []
collector_messages=[]

# =====================================
# CPU ALERTS
# =====================================

cpu_status = report["cpu"]["status"]

if cpu_status == "FAILED":
    collector_messages.append({
        "collector": "CPU",
        "severity": "Critical",
        "message": "CPU collector failed"})

elif cpu_status == "PARTIAL":
    collector_messages.append({
        "collector": "CPU",
        "severity": "Warning",
        "message": "CPU collector returned partial data" })

cpu_metrics = report["cpu"]["metrics"]
if cpu_metrics:
    cpu_usage = cpu_metrics.get("cpu_usage_percent")

    if cpu_usage is not None:
        if cpu_usage > 90:
            alerts.append({
                "metric": "cpu_usage",
                "observed_value": cpu_usage,
                "threshold": 90,
                "severity": "Critical",
                "message": "Critical CPU utilization"})

        elif cpu_usage > 75:
            alerts.append({
                "metric": "cpu_usage",
                "observed_value": cpu_usage,
                "threshold": 75,
                "severity": "Warning",
                "message": "High CPU utilization"})

# =====================================
# MEMORY ALERTS
# =====================================

memory_status = report["memory"]["status"]

if memory_status == "FAILED":
    collector_messages.append({
        "collector": "Memory",
        "severity": "Critical",
        "message": "Memory collector failed" })

elif memory_status == "PARTIAL":
    collector_messages.append({
        "collector": "Memory",
        "severity": "Warning",
        "message": "Memory collector returned partial data"})

memory_metrics = report["memory"]["metrics"]

if memory_metrics:
    available_memory = memory_metrics.get("Available memory")
    total_memory = memory_metrics.get("Total memory")

    if (available_memory is not None and total_memory is not None and total_memory > 0):
        available_percent = ( available_memory / total_memory ) * 100
        if available_percent < 5:
            alerts.append({
                "metric": "memory_available_percent",
                "observed_value": round(available_percent,2),
                "threshold": 5,
                "severity": "Critical",
                "message": "Critically low memory"})

        elif available_percent < 15:
            alerts.append({
                "metric": "memory_available_percent",
                "observed_value": round(available_percent,2),
                "threshold": 15,
                "severity": "Warning",
                "message": "Low available memory"})

# =====================================
# DISK ALERTS
# =====================================

disk_status = report["disk"]["status"]
if disk_status == "FAILED":
    collector_messages.append({
        "collector": "Disk",
        "severity": "Critical",
        "message": "Disk collector failed"})

elif disk_status == "PARTIAL":
    collector_messages.append({
        "collector": "Disk",
        "severity": "Warning",
        "message": "Disk collector returned partial data" })

disk_filesystems = report["disk"]["filesystems"]
if disk_filesystems:
    for filesystem in disk_filesystems:
        if filesystem["mount"] != "/":
            continue
        usage = int(filesystem["usage_percent"].strip("%"))

        if usage > 90:
            alerts.append({
                "metric": "disk_usage",
                "filesystem": filesystem["filesystem"],
                "observed_value": usage,
                "threshold": 90,
                "severity": "Critical",
                "message": "Critical disk utilization"})

        elif usage > 75:
            alerts.append({
                "metric": "disk_usage",
                "filesystem": filesystem["filesystem"],
                "observed_value": usage,
                "threshold": 75,
                "severity": "Warning",
                "message": "High disk utilization"})

        inode_usage = filesystem.get("inode_usage")

        if inode_usage:
            inode_usage = int(inode_usage.strip("%"))

            if inode_usage > 95:
                alerts.append({
                    "metric": "inode_usage",
                    "filesystem": filesystem["filesystem"],
                    "observed_value": inode_usage,
                    "threshold": 95,
                    "severity": "Critical",
                    "message": "Critical inode utilization" })

            elif inode_usage > 85:
                alerts.append({
                    "metric": "inode_usage",
                    "filesystem": filesystem["filesystem"],
                    "observed_value": inode_usage,
                    "threshold": 85,
                    "severity": "Warning",
                    "message": "High inode utilization"})

# =====================================
# NETWORK ALERTS
# =====================================

network_status = report["network"]["status"]

if network_status == "FAILED":
    collector_messages.append({
        "collector": "Network",
        "severity": "Critical",
        "message": "Network collector failed"})

elif network_status == "PARTIAL":
    collector_messages.append({
        "collector": "Network",
        "severity": "Warning",
        "message": "Network collector returned partial data"})

elif old_report:

    current = report["network"]["interfaces"]
    previous = old_report["network"]["interfaces"]

    if current and previous:
        for curr, prev in zip(current,previous):

            rx_delta = ( curr["rx_errors"]- prev["rx_errors"])
            tx_delta = ( curr["tx_errors"]- prev["tx_errors"])

            if rx_delta > 0:
                alerts.append({
                    "metric": "network_rx_errors",
                    "interface": curr["interface_name"],
                    "observed_value": rx_delta,
                    "severity": "Warning",
                    "message": "RX errors increased"})

            if tx_delta > 0:
                alerts.append({
                    "metric": "network_tx_errors",
                    "interface": curr["interface_name"],
                    "observed_value": tx_delta,
                    "severity": "Warning",
                    "message": "TX errors increased"})

# =====================================
# OVERALL ALERT STATUS
# =====================================

System_Health = "HEALTHY"

if any(alert["severity"] == "Critical" for alert in alerts):
    System_Health = "CRITICAL"
elif alerts:
    System_Health = "WARNING"

# =====================================
# STORE RESULT
# =====================================

report["alerts"] = alerts
report["System_Health"] = System_Health
report['hostname']=socket.gethostname()
report['Collector Messages']=collector_messages

with open(latest_file, "w") as file:
    json.dump(report,file,indent=4)

print(f"Updated report: {latest_file}")
#print(f"Overall alert status: {overall_status}")
#print(f"Total alerts: {len(alerts)}")


response=requests.post(f"{BACKEND_URL}/reports",json=report,timeout=15)
response.raise_for_status()
print(response.json())