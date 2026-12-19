from fastapi import FastAPI, HTTPException, Query
import sqlite3
import json
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path

DB_PATH=os.getenv("DB_PATH",str(Path(__file__).resolve().parent/"monitoring.db"))
Path(DB_PATH).parent.mkdir(parents=True,exist_ok=True)

app=FastAPI(title="Health Check Observatory API")

origins=[
    "http://localhost:5500",
    "https://localhost:5500",
    "http://127.0.0.1:5500"
]

app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["*"])

def get_connection():
    conn=sqlite3.connect(DB_PATH)

    conn.row_factory=sqlite3.Row

    return conn

def init_db():
    with get_connection() as conn:
        conn.execute(""" CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT,
                hostname TEXT, timestamp TEXT,
                system_health TEXT, cpu_status TEXT,
                cpu_usage_percent REAL, memory_status TEXT,
                disk_status TEXT, disk_usage REAL,
                network_status TEXT, raw_json TEXT ) """)


        conn.execute(""" CREATE TABLE IF NOT EXISTS Collector_Messages ( id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id INTEGER,
            collector TEXT,
            severity TEXT,
            message TEXT,

            FOREIGN KEY(report_id) REFERENCES reports(id))""")

init_db()

def decode_report(row):
    if row is None :
        return None
    try:
        report= json.loads(row["raw_json"])

    except (ValueError,TypeError):

        raise HTTPException(status_code=500, detail="Stored report contains invalid JSON")
    
    return report



########################
#Store incoming reports
########################

@app.post("/reports",status_code=201)
def create_report(report:dict):

    cpu=report.get("cpu") or {}
    memory=report.get("memory") or {}
    disk= report.get("disk") or {}
    network=report.get("network") or {}
    cpu_metrics=cpu.get("metrics") or {}

    hostname=report.get("hostname")
    timestamp=report.get("timestamp")
    system_health=report.get("System_Health")

    cpu_status=cpu.get("status")
    cpu_usage_percent=cpu_metrics.get("cpu_usage_percent")

    memory_status=memory.get("status")
    disk_status=disk.get("status")
    disk_usage= None

    for i in disk.get("filesystems") or []:
        if i.get("mount")=="/":
            try:
                disk_usage=float(str(i["usage_percent"]).replace("%",""))
            except:
                disk_usage=None
            break

    network_status=network.get("status")
    
    with get_connection() as conn:
    
        cursor=conn.execute(""" INSERT INTO reports(hostname, timestamp, system_health, cpu_status, cpu_usage_percent,
                    memory_status, disk_status, disk_usage, network_status, raw_json) VALUES(?,?,?,?,?,?,?,?,?,?)""", 

                    (hostname,timestamp, system_health, cpu_status, cpu_usage_percent, memory_status, disk_status,
                        disk_usage, network_status, json.dumps(report))   )

        report_id= cursor.lastrowid

        for msg in report.get("Collector Messages") or []:
            conn.execute(""" INSERT INTO Collector_Messages( report_id, collector, severity, message) VALUES(?,?,?,?)""",

                        (report_id, msg.get("collector"), msg.get("severity"), msg.get("message"))  )
        

    return {"message":"Report recieved sucessfully","report__id":report_id}


@app.get("/latest-report")
def latest_report():

    with get_connection() as conn:
        row=conn.execute(""" SELECT raw_json FROM reports ORDER BY timestamp DESC, id DESC LIMIT 1""").fetchone()
    
    if row is None:
        raise HTTPException(status_code=404,detail="No monitoring reports available")
    
    return decode_report(row)


@app.get("/cpu-history")
def cpu_graph():
    with get_connection() as conn:

        rows=conn.execute("""SELECT timestamp, cpu_usage_percent FROM reports ORDER BY id ASC""").fetchall()
    return [dict(row) for row in rows]


@app.get("/history")
def report_history():
    with get_connection() as conn:
        rows=conn.execute(""" SELECT id,raw_json FROM reports ORDER BY timestamp DESC, id DESC """).fetchall()
        result=[]

    for row in reversed(rows):
        report=decode_report(row)

        result.append({"id":row["id"],"report":report})
        
    return result


@app.get("/collector-health")
def collector_health():
    with get_connection() as conn :
        row=conn.execute("""SELECT id FROM reports ORDER BY id DESC LIMIT 1""").fetchone()
    
        if row is None :
            return []
        
        messages=conn.execute(""" SELECT collector,severity, message 
                FROM Collector_Messages WHERE report_id=? ORDER BY id ASC""",
                (row["id"],)).fetchall()
    return [dict(msg) for msg in messages]