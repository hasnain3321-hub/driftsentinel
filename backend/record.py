import json
import sqlite3
import sys
import time

data = json.load(sys.stdin)
now = time.time()

with sqlite3.connect("/app/database/incidents.db", timeout=10) as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS live_status (
            id INTEGER PRIMARY KEY,
            payload TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS recovery_state (
            id INTEGER PRIMARY KEY,
            started REAL,
            incident_id INTEGER
        )
    """)

    conn.execute("""
        INSERT OR REPLACE INTO live_status
        VALUES (1, ?)
    """, (json.dumps(data),))

    state = conn.execute(
        "SELECT started, incident_id FROM recovery_state WHERE id=1"
    ).fetchone()

    drift = data["replicas"] != 1 or data["sync"] == "OutOfSync"

    recovered = (
        data["replicas"] == 1
        and data["ready"] == 1
        and data["sync"] == "Synced"
        and data["health"] == "Healthy"
    )

    if drift and not state:
        cursor = conn.execute("""
            INSERT INTO incidents(title,status)
            VALUES ('Configuration drift detected','Recovering')
        """)
        conn.execute(
            "INSERT INTO recovery_state VALUES (1,?,?)",
            (now, cursor.lastrowid)
        )

    elif state and recovered:
        conn.execute("""
            UPDATE incidents
            SET status='Recovered', recovery_seconds=?
            WHERE id=?
        """, (round(now-state[0], 2), state[1]))

        conn.execute("DELETE FROM recovery_state WHERE id=1")
