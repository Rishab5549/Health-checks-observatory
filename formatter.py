import csv
import json
import os
from datetime import datetime

timestamp = datetime.now().strftime("%Y-%m-%d-%H:%M:%S")

# =====================================
# CPU
# =====================================

cpu_collector_status = "FAILED"
top_cpu_processes = None
cpu_performance_metrics=None
if os.path.exists("data/cpu_metrics.txt"):
    cpu_performance_metrics = {}

    with open("data/cpu_metrics.txt") as file:
        for line in file:
            key, value = line.strip().split("=", 1)
            cpu_performance_metrics[key] = (float(value)  if value  else None)

    cpu_collector_status = "HEALTHY"

    if any(value is None for value in cpu_performance_metrics.values()):
        cpu_collector_status = "PARTIAL"

if os.path.exists("data/cpu.tsv"):
    top_cpu_processes = []
    with open("data/cpu.tsv") as file:
        reader = csv.DictReader(file, delimiter="\t")

        for row in reader:
            top_cpu_processes.append({
                "pid": int(row["pid"]),
                "process_name": row["process-name"],
                "cpu_percent": float(row["cpu-percent"]) })


# =====================================
# MEMORY
# =====================================

machine_memory_metrics = {}
top_memory_processes = None
memory_collector_status = "FAILED"

if os.path.exists("data/memory-fields.txt"):

    with open("data/memory-fields.txt") as file:
        for line in file:
            key, value = line.strip().split("=", 1)
            machine_memory_metrics[key] = (float(value) if value else None )
    
    memory_collector_status = "HEALTHY"

    if any(value is None for value in machine_memory_metrics.values()):
        memory_collector_status = "PARTIAL"

if os.path.exists("data/memory-processes.tsv"):
    top_memory_processes = []

    with open("data/memory-processes.tsv") as file:
        reader = csv.DictReader(file, delimiter="\t")
        for row in reader:
            top_memory_processes.append({
                "pid": int(row["PID"]),
                "command": row["COMMAND"],
                "memory_percent": float(row["%MEM"]) })

# =====================================
# DISK
# =====================================

disk_collector_status = "FAILED"
disk_stats=None

if os.path.exists("data/disk-stats.tsv"):

    disk_stats = []
    with open("data/disk-stats.tsv") as file:
        reader = csv.DictReader(file, delimiter="\t")
        for row in reader:
            disk_stats.append({
                "filesystem": row["f-name"],
                "mount": row["mount"],
                "total_space": float(row["total_space"]),
                "used_space": float(row["used_space"]),
                "available_space": float(row["avail_space"]),
                "usage_percent": row["usage%"],
                "inode_usage": None   
            })

    disk_collector_status = "HEALTHY"

if disk_stats is not None:
    if os.path.exists("data/disk-inodes.tsv"):
        inode_lookup = {}

        with open("data/disk-inodes.tsv") as file:
            reader = csv.DictReader(file, delimiter="\t")
            for row in reader:
                inode_lookup[row["f-name"]] = row["Iusage%"]

        for filesystem in disk_stats:
            filesystem["inode_usage"] = inode_lookup.get( filesystem["filesystem"])

    else:
        disk_collector_status = "PARTIAL"

# =====================================
# NETWORK
# =====================================

network_collector_status = "FAILED"

device_network_ips = []
device_network_states = []
device_network_interfaces = None

if os.path.exists("data/network-ip.tsv"):
    with open("data/network-ip.tsv") as file:
        device_network_ips = [line.strip() for line in file]

if os.path.exists("data/network-status.tsv"):
    with open("data/network-status.tsv") as file:
        device_network_states = [line.strip() for line in file]

if os.path.exists("data/network-interfaces.tsv"):

    device_network_interfaces = []
    network_collector_status = "HEALTHY"
    with open("data/network-interfaces.tsv") as file:

        reader = csv.DictReader(file,delimiter="\t")
        for idx, row in enumerate(reader):

            ip = (device_network_ips[idx] if idx < len(device_network_ips)  else None )
            state = ( device_network_states[idx] if idx < len(device_network_states) else None)

            if ip is None or state is None:
                network_collector_status = "PARTIAL"

            device_network_interfaces.append({
                "interface_name": row["IName"],
                "ip": ip,
                "state": state, "rx_bytes": int(row["Rbytes"]),
                "rx_packets": int(row["Rpackets"]),"rx_errors": int(row["Rerror"]),
                "rx_drops": int(row["Rdrop"]), "tx_bytes": int(row["Tbytes"]),
                "tx_packets": int(row["Tpackets"]),"tx_errors": int(row["Terror"]),
                "tx_drops": int(row["Tdrop"]) 
            })

# =====================================
# FINAL REPORT
# =====================================

report = {
    "timestamp": timestamp,

    "cpu": {
        "status": cpu_collector_status,
        "metrics": cpu_performance_metrics,
        "top_processes": top_cpu_processes
    },

    "memory": {
        "status": memory_collector_status,
        "metrics": machine_memory_metrics,
        "top_processes": top_memory_processes
    },

    "disk": {
        "status": disk_collector_status,
        "filesystems": disk_stats
    },

    "network": {
        "status": network_collector_status,
        "interfaces": device_network_interfaces
    }
}

os.makedirs("reports", exist_ok=True)
filename = f"reports/report_{timestamp}.json"

with open(filename, "w") as file:
    json.dump(report, file, indent=4)
