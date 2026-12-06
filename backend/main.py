import json
from datetime import datetime, timezone
import os
import sqlite3
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI(title="DriftSentinel API", version="0.1.0")
ROOT = Path(__file__).resolve().parent.parent
DB = Path(os.getenv("DB_PATH", str(ROOT / "database" / "incidents.db")))
DB.parent.mkdir(parents=True, exist_ok=True)

with sqlite3.connect(DB) as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT NOT NULL,
            recovery_seconds REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

@app.get("/")
def home():
    return FileResponse(ROOT / "frontend" / "index.html")

@app.get("/api/health")
def health():
    with sqlite3.connect(DB) as conn:
        conn.execute("SELECT 1")
    return {"status": "healthy", "database": "connected"}

@app.get("/api/dashboard")
def dashboard():
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        count = conn.execute(
            "SELECT COUNT(*) FROM incidents"
        ).fetchone()[0]
        avg = conn.execute(
            "SELECT AVG(recovery_seconds) FROM incidents WHERE status='Recovered'"
        ).fetchone()[0]
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY id DESC LIMIT 20"
        ).fetchall()

    live = {}
    with sqlite3.connect(DB) as conn:
        exists = conn.execute(
            "SELECT name FROM sqlite_master WHERE name='live_status'"
        ).fetchone()
        if exists:
            row = conn.execute(
                "SELECT payload FROM live_status WHERE id=1"
            ).fetchone()
            if row:
                live = json.loads(row[0])

    if live:
        age = (datetime.now(timezone.utc) -
               datetime.fromisoformat(live["timestamp"])).total_seconds()
        if age > 20:
            live = {"sync": "Stale", "health": "Unknown"}

    return {
        "sync": live.get("sync", "Pending"),
        "health": live.get("health", "Unknown"),
        "incidents": count,
        "mean_recovery": round(avg, 2) if avg is not None else None,
        "timeline": [dict(row) for row in rows]
    }

@app.get("/api/intelligence")
def intelligence():
    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT payload FROM live_status WHERE id=1"
        ).fetchone()

    if not row:
        return {"status": "Unavailable", "risk_score": None}

    live = json.loads(row[0])
    age = (datetime.now(timezone.utc) -
           datetime.fromisoformat(live["timestamp"])).total_seconds()

    if age > 20:
        return {"status": "Stale", "risk_score": None}

    expected = 1
    actual = live["replicas"]
    ready = live["ready"]

    risk = min(100,
        (40 if actual != expected else 0) +
        (30 if ready != expected else 0) +
        (20 if live["sync"] != "Synced" else 0) +
        (10 if live["health"] != "Healthy" else 0)
    )

    return {
        "status": "Live",
        "git_expected_replicas": expected,
        "live_replicas": actual,
        "ready_replicas": ready,
        "drift": actual != expected,
        "risk_score": risk,
        "risk_level": "Low" if risk < 30 else
                      "Medium" if risk < 60 else "High",
        "timestamp": live["timestamp"]
    }
