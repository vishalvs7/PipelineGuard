from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import json
import subprocess
import threading
from pathlib import Path
import database

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

REPORTS_PATH = Path("reports/unified_report.json")

def load_current_report():
    """Load the current report from file"""
    if not REPORTS_PATH.exists():
        return None
    
    with open(REPORTS_PATH) as f:
        return json.load(f)

@app.route('/')
def serve_dashboard():
    return send_from_directory('../frontend', 'index.html')

@app.route('/api/scan-results')
def get_scan_results():
    """Get latest scan results (from database)"""
    latest = database.get_latest_scan()
    if latest:
        return jsonify(latest['report_json'])
    return jsonify({"total_findings": 0, "severity_summary": {}})

@app.route('/api/severity-summary')
def get_severity_summary():
    latest = database.get_latest_scan()
    if latest:
        return jsonify(latest['report_json']['severity_summary'])
    return jsonify({})

@app.route('/api/findings')
def get_findings():
    latest = database.get_latest_scan()
    if latest:
        return jsonify(latest['report_json']['findings'])
    return jsonify([])

@app.route('/api/scan-history')
def get_scan_history():
    """Get all scans for trend analysis"""
    scans = database.get_all_scans()
    return jsonify(scans)

@app.route('/api/trends')
def get_trends():
    """Get severity trends over time"""
    scans = database.get_all_scans()
    trends = {
        'timestamps': [],
        'critical': [],
        'high': [],
        'medium': [],
        'low': [],
        'total': []
    }
    
    for scan in reversed(scans):  # Oldest to newest
        trends['timestamps'].append(scan['timestamp'][:10])  # Just date
        trends['critical'].append(scan['critical'])
        trends['high'].append(scan['high'])
        trends['medium'].append(scan['medium'])
        trends['low'].append(scan['low'])
        trends['total'].append(scan['total_findings'])
    
    return jsonify(trends)

@app.route('/api/run-scan', methods=['POST'])
def run_scan():
    """Trigger a new security scan (runs in background)"""
    def scan_in_background():
        # Run the scan script
        subprocess.run(['./scripts/local_scan.sh'], cwd=Path.cwd())
        # Parse reports
        subprocess.run(['python3', 'scripts/parse_reports.py'], cwd=Path.cwd())
        # Load and save to database
        report = load_current_report()
        if report:
            database.save_scan(report)
    
    thread = threading.Thread(target=scan_in_background)
    thread.start()
    
    return jsonify({"message": "Scan started in background"}), 202

if __name__ == '__main__':
    # Load current report into database if exists
    current_report = load_current_report()
    if current_report and not database.get_latest_scan():
        database.save_scan(current_report)
    
    app.run(debug=True, host='0.0.0.0', port=5000)