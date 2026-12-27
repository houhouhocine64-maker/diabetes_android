import sqlite3
import datetime
from pathlib import Path

DB_PATH = Path.home() / ".diabetes_tracker.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS glucose_readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
        value_mgdl REAL NOT NULL, notes TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS insulin_doses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
        insulin_type TEXT NOT NULL, units REAL NOT NULL, notes TEXT)''')
    conn.commit(); conn.close()

def insert_glucose(ts, value, notes=""):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO glucose_readings (timestamp, value_mgdl, notes) VALUES (?,?,?)", (ts, value, notes))
    conn.commit(); conn.close()

def insert_insulin(ts, itype, units, notes=""):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT INTO insulin_doses (timestamp, insulin_type, units, notes) VALUES (?,?,?,?)", (ts, itype, units, notes))
    conn.commit(); conn.close()

def get_glucose_by_date(date_str):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT timestamp, value_mgdl, notes FROM glucose_readings WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                        (f"{date_str}T00:00:00", f"{date_str}T23:59:59")).fetchall()
    conn.close(); return rows

def get_insulin_by_date(date_str):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT timestamp, insulin_type, units, notes FROM insulin_doses WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                        (f"{date_str}T00:00:00", f"{date_str}T23:59:59")).fetchall()
    conn.close(); return rows

def get_avg_glucose(days, ref_date=None):
    if ref_date is None: ref_date = datetime.date.today()
    end = ref_date.strftime("%Y-%m-%d")
    start = (ref_date - datetime.timedelta(days=days - 1)).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT AVG(value_mgdl), COUNT(*) FROM glucose_readings WHERE timestamp BETWEEN ? AND ?",
                       (f"{start}T00:00:00", f"{end}T23:59:59")).fetchone()
    conn.close()
    avg, cnt = row
    return (avg, cnt) if cnt > 0 else (None, 0)
