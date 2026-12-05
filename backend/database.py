import os
import sqlite3
from datetime import datetime, timedelta, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), "forest_guard.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS readings (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    zone        TEXT    NOT NULL,
                    node_id     TEXT    NOT NULL,
                    temperature REAL    NOT NULL,
                    humidity    REAL    NOT NULL,
                    smoke       REAL    NOT NULL,
                    flame       INTEGER NOT NULL,
                    battery     REAL    NOT NULL,
                    created_at  TEXT    NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    reading_id INTEGER NOT NULL,
                    zone       TEXT    NOT NULL,
                    node_id    TEXT    NOT NULL,
                    alert_type TEXT    NOT NULL,
                    severity   TEXT    NOT NULL,
                    message    TEXT    NOT NULL,
                    created_at TEXT    NOT NULL,
                    FOREIGN KEY (reading_id) REFERENCES readings(id)
                )
            """)
    finally:
        conn.close()
    conn = get_connection()
    try:
        with conn:
                        conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    reading_id INTEGER NOT NULL,
                    zone       TEXT    NOT NULL,
                    node_id    TEXT    NOT NULL,
                    alert_type TEXT    NOT NULL,
                    severity   TEXT    NOT NULL,
                    message    TEXT    NOT NULL,
                    created_at TEXT    NOT NULL,
                    FOREIGN KEY (reading_id) REFERENCES readings(id)
                )
            """)
    finally:
        conn.close()


def save_reading(zone, data):
    created_at = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO readings
                    (zone, node_id, temperature, humidity, smoke, flame, battery, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    zone,
                    data["node_id"],
                    data["temperature"],
                    data["humidity"],
                    data["smoke"],
                    data["flame"],
                    data["battery"],
                    created_at,
                ),
            )
            return cursor.lastrowid
    finally:
        conn.close()
def save_alert(reading_id, zone, node_id, alert_type, severity, message):
    created_at = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                """
                INSERT INTO alerts
                    (reading_id, zone, node_id, alert_type, severity, message, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (reading_id, zone, node_id, alert_type, severity, message, created_at),
            )
    finally:
        conn.close()


def recent_alert_exists(node_id, alert_type, minutes=5):
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM alerts WHERE node_id = ? AND alert_type = ? AND created_at >= ? LIMIT 1",
            (node_id, alert_type, cutoff),
        ).fetchone()
        return row is not None
    finally:
        conn.close()