import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path("dashboard/backend/scans.db")

def init_db():
    """Create database tables if they don't exist"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            total_findings INTEGER,
            critical INTEGER,
            high INTEGER,
            medium INTEGER,
            low INTEGER,
            report_json TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def save_scan(report_data):
    """Save a scan result to database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO scans (timestamp, total_findings, critical, high, medium, low, report_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        report_data['timestamp'],
        report_data['total_findings'],
        report_data['severity_summary'].get('CRITICAL', 0),
        report_data['severity_summary'].get('HIGH', 0),
        report_data['severity_summary'].get('MEDIUM', 0),
        report_data['severity_summary'].get('LOW', 0),
        json.dumps(report_data)
    ))
    
    conn.commit()
    conn.close()

def get_all_scans():
    """Get all scans from database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM scans ORDER BY timestamp DESC')
    rows = cursor.fetchall()
    
    scans = []
    for row in rows:
        scans.append({
            'id': row[0],
            'timestamp': row[1],
            'total_findings': row[2],
            'critical': row[3],
            'high': row[4],
            'medium': row[5],
            'low': row[6]
        })
    
    conn.close()
    return scans

def get_latest_scan():
    """Get the most recent scan"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM scans ORDER BY timestamp DESC LIMIT 1')
    row = cursor.fetchone()
    
    conn.close()
    
    if row:
        return {
            'id': row[0],
            'timestamp': row[1],
            'total_findings': row[2],
            'critical': row[3],
            'high': row[4],
            'medium': row[5],
            'low': row[6],
            'report_json': json.loads(row[7])
        }
    return None

# Initialize database on import
init_db()