#!/bin/bash

echo "═══════════════════════════════════════════════"
echo "🔒 Secure DevOps Pipeline - Security Scan"
echo "═══════════════════════════════════════════════"

mkdir -p reports

FAILED=0

echo ""
echo "📌 [1/3] Running Bandit (Python Security)..."
bandit -r app -f json -o reports/bandit.json -lll

echo ""
echo "📌 [2/3] Running Trivy (Filesystem Scan)..."
trivy fs --format json --output reports/trivy.json app/

echo ""
echo "📌 [3/3] Running Checkov (IaC Security)..."
checkov -d infra --output json --output-file-path reports/checkov.json

echo ""
echo "═══════════════════════════════════════════════"
echo "✅ Scans complete! Reports saved in reports/"
echo "═══════════════════════════════════════════════"