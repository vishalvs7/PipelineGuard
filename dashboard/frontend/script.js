// API endpoints
const API_BASE = 'http://localhost:5000/api';

// Load data when page loads
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
});

async function loadDashboard() {
    try {
        // Fetch scan results
        const response = await fetch(`${API_BASE}/scan-results`);
        const data = await response.json();

        // Update stats
        document.getElementById('totalFindings').textContent = data.total_findings;
        document.getElementById('criticalCount').textContent = data.severity_summary.CRITICAL || 0;
        document.getElementById('highCount').textContent = data.severity_summary.HIGH || 0;
        document.getElementById('mediumCount').textContent = data.severity_summary.MEDIUM || 0;
        document.getElementById('lowCount').textContent = data.severity_summary.LOW || 0;

        // Create chart
        createChart(data.severity_summary);

        // Load findings table
        loadFindings();

    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

function createChart(severityData) {
    const ctx = document.getElementById('severityChart').getContext('2d');

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Critical', 'High', 'Medium', 'Low'],
            datasets: [{
                data: [
                    severityData.CRITICAL || 0,
                    severityData.HIGH || 0,
                    severityData.MEDIUM || 0,
                    severityData.LOW || 0
                ],
                backgroundColor: ['#dc3545', '#fd7e14', '#ffc107', '#28a745'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                },
                title: {
                    display: true,
                    text: 'Vulnerabilities by Severity'
                }
            }
        }
    });
}

async function loadFindings(filter = 'all') {
    try {
        const response = await fetch(`${API_BASE}/findings`);
        const findings = await response.json();

        // Filter findings
        let filteredFindings = findings;
        if (filter !== 'all') {
            filteredFindings = findings.filter(f => f.severity === filter);
        }

        // Render table
        const tbody = document.getElementById('findingsBody');
        tbody.innerHTML = '';

        filteredFindings.forEach(finding => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td>${finding.tool}</td>
                <td class="severity-${finding.severity}">${finding.severity}</td>
                <td>${finding.file.split('/').pop()}</td>
                <td>${finding.line || '-'}</td>
                <td>${finding.description.substring(0, 100)}${finding.description.length > 100 ? '...' : ''}</td>
            `;
        });

    } catch (error) {
        console.error('Error loading findings:', error);
    }
}

// Filter buttons
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        loadFindings(btn.dataset.filter);
    });
});