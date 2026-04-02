#!/usr/bin/env python3

import json
import os
from datetime import datetime
from pathlib import Path

REPORTS_DIR = Path("reports")
OUTPUT_FILE = REPORTS_DIR / "unified_report.json"

def parse_bandit():
    findings = []
    file_path = REPORTS_DIR / "bandit.json"
    if not file_path.exists() or not file_path.is_file():
        return findings
    
    with open(file_path) as f:
        data = json.load(f)
    
    for result in data.get("results", []):
        findings.append({
            "tool": "Bandit",
            "severity": result.get("issue_severity", "MEDIUM").upper(),
            "file": result.get("filename", ""),
            "line": result.get("line_number", 0),
            "description": result.get("issue_text", ""),
            "cwe": result.get("issue_cwe", {}).get("id", "N/A")
        })
    return findings

def parse_trivy():
    findings = []
    file_path = REPORTS_DIR / "trivy.json"
    if not file_path.exists() or not file_path.is_file():
        return findings
    
    with open(file_path) as f:
        data = json.load(f)
    
    for result in data.get("Results", []):
        for vuln in result.get("Vulnerabilities", []):
            findings.append({
                "tool": "Trivy",
                "severity": vuln.get("Severity", "UNKNOWN"),
                "file": result.get("Target", ""),
                "line": 0,
                "description": f"{vuln.get('VulnerabilityID', '')}: {vuln.get('Title', '')}",
                "cwe": vuln.get("CweIDs", ["N/A"])[0] if vuln.get("CweIDs") else "N/A"
            })
    return findings

def parse_checkov():
    findings = []
    checkov_path = REPORTS_DIR / "checkov.json"
    
    # Check if checkov.json exists and is a directory
    if checkov_path.exists():
        if checkov_path.is_dir():
            # Look for JSON files inside the directory
            json_files = list(checkov_path.glob("*.json"))
            if json_files:
                file_path = json_files[0]
            else:
                return findings
        else:
            file_path = checkov_path
    else:
        return findings
    
    try:
        with open(file_path) as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return findings
    
    for check in data.get("results", {}).get("failed_checks", []):
        severity = check.get("severity", "MEDIUM")
        if severity is None:
            severity = "MEDIUM"
        
        findings.append({
            "tool": "Checkov",
            "severity": severity.upper(),
            "file": check.get("file_path", ""),
            "line": check.get("file_line_range", [0])[0] if check.get("file_line_range") else 0,
            "description": check.get("check_name", ""),
            "cwe": check.get("check_id", "N/A")
        })
    return findings

def main():
    all_findings = []
    all_findings.extend(parse_bandit())
    all_findings.extend(parse_trivy())
    all_findings.extend(parse_checkov())
    
    severity_summary = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for f in all_findings:
        sev = f["severity"].upper()
        if sev in severity_summary:
            severity_summary[sev] += 1
    
    unified = {
        "timestamp": datetime.now().isoformat(),
        "total_findings": len(all_findings),
        "severity_summary": severity_summary,
        "findings": all_findings
    }
    
    with open(OUTPUT_FILE, "w") as f:
        json.dump(unified, f, indent=2)
    
    print(f"✅ Unified report saved to {OUTPUT_FILE}")
    print(f"📊 Total findings: {len(all_findings)}")
    print(f"   Critical: {severity_summary['CRITICAL']}, High: {severity_summary['HIGH']}")
    print(f"   Medium: {severity_summary['MEDIUM']}, Low: {severity_summary['LOW']}")

if __name__ == "__main__":
    main()