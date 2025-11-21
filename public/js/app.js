const API_URL = 'http://localhost:3000/api';

let currentPage = 1;
let currentFilters = {};
let charts = {};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    loadDashboard();
    initFormHandlers();
    initSearchHandler();
});

// Navigation
function initNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const view = e.currentTarget.dataset.view;
            switchView(view);
        });
    });
}

function switchView(viewName) {
    // Update navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    document.querySelector(`[data-view="${viewName}"]`).classList.add('active');

    // Update views
    document.querySelectorAll('.view').forEach(view => {
        view.classList.remove('active');
    });
    document.getElementById(`${viewName}-view`).classList.add('active');

    // Update title
    const titles = {
        'dashboard': 'Dashboard Overview',
        'violations': 'All Violations',
        'analytics': 'Analytics & Reports',
        'add-violation': 'Add New Violation'
    };
    document.getElementById('page-title').textContent = titles[viewName];

    // Load data
    switch(viewName) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'violations':
            loadViolations();
            break;
        case 'analytics':
            loadAnalytics();
            break;
    }
}

// Dashboard
async function loadDashboard() {
    try {
        const [overview, recent, dailyTrend, byType] = await Promise.all([
            fetch(`${API_URL}/statistics/overview`).then(r => r.json()),
            fetch(`${API_URL}/statistics/recent?limit=5`).then(r => r.json()),
            fetch(`${API_URL}/statistics/daily-trend?days=7`).then(r => r.json()),
            fetch(`${API_URL}/statistics/by-type?days=30`).then(r => r.json())
        ]);

        updateStatCards(overview.data);
        updateRecentViolations(recent.data);
        renderTrendChart(dailyTrend.data);
        renderTypeChart(byType.data);
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showNotification('Error loading dashboard data', 'error');
    }
}

function updateStatCards(data) {
    document.getElementById('total-violations').textContent = data.total_violations || 0;
    document.getElementById('unique-vehicles').textContent = data.unique_vehicles || 0;
    document.getElementById('total-fines').textContent = `₹${(data.total_fines || 0).toLocaleString()}`;
    document.getElementById('avg-confidence').textContent = `${(data.avg_confidence || 0).toFixed(1)}%`;
}

function updateRecentViolations(violations) {
    const tbody = document.querySelector('#recent-violations-table tbody');
    tbody.innerHTML = violations.map(v => `
        <tr>
            <td><strong>${v.vehicle_number}</strong></td>
            <td>${formatViolationType(v.violation_type)}</td>
            <td>${v.location}</td>
            <td>${formatDateTime(v.timestamp)}</td>
            <td>₹${v.fine_amount}</td>
            <td><span class="status-badge status-${v.status}">${v.status}</span></td>
        </tr>
    `).join('');
}

function renderTrendChart(data) {
    const ctx = document.getElementById('trendChart');
    
    if (charts.trend) {
        charts.trend.destroy();
    }

    charts.trend = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => formatDate(d.date)),
            datasets: [{
                label: 'Violations',
                data: data.map(d => d.violations),
                borderColor: '#4f46e5',
                backgroundColor: 'rgba(79, 70, 229, 0.1)',
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function renderTypeChart(data) {
    const ctx = document.getElementById('typeChart');
    
    if (charts.type) {
        charts.type.destroy();
    }

    charts.type = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.map(d => formatViolationType(d.violation_type)),
            datasets: [{
                data: data.map(d => d.count),
                backgroundColor: [
                    '#ff6b6b', '#4ecdc4', '#ffd93d', '#6bcf7f',
                    '#a29bfe', '#fd79a8', '#fdcb6e', '#e17055'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true
        }
    });
}

// Violations
async function loadViolations(page = 1) {
    try {
        const params = new URLSearchParams({
            page,
            limit: 20,
            ...currentFilters
        });

        const response = await fetch(`${API_URL}/violations?${params}`);
        const data = await response.json();

        updateViolationsTable(data.data);
        updatePagination(data.pagination);
    } catch (error) {
        console.error('Error loading violations:', error);
        showNotification('Error loading violations', 'error');
    }
}

function updateViolationsTable(violations) {
    const tbody = document.querySelector('#violations-table tbody');
    tbody.innerHTML = violations.map(v => `
        <tr>
            <td>${v.id}</td>
            <td><strong>${v.vehicle_number}</strong></td>
            <td>${formatViolationType(v.violation_type)}</td>
            <td>${v.location}</td>
            <td>${formatDateTime(v.timestamp)}</td>
            <td>${v.confidence_score}%</td>
            <td>₹${v.fine_amount}</td>
            <td><span class="status-badge status-${v.status}">${v.status}</span></td>
            <td>
                <button class="btn-action" onclick="viewViolation(${v.id})">
                    <i class="fas fa-eye"></i>
                </button>
                <button class="btn-action btn-danger" onclick="deleteViolation(${v.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function updatePagination(pagination) {
    const paginationDiv = document.getElementById('pagination');
    const buttons = [];

    for (let i = 1; i <= pagination.pages; i++) {
        buttons.push(`
            <button class="${i === pagination.page ? 'active' : ''}" 
                    onclick="loadViolations(${i})">
                ${i}
            </button>
        `);
    }

    paginationDiv.innerHTML = buttons.join('');
}

// Analytics
async function loadAnalytics() {
    try {
        const [hourly, locations, topViolators] = await Promise.all([
            fetch(`${API_URL}/statistics/hourly-distribution`).then(r => r.json()),
            fetch(`${API_URL}/statistics/by-location`).then(r => r.json()),
            fetch(`${API_URL}/statistics/top-violators?limit=10`).then(r => r.json())
        ]);

        renderHourlyChart(hourly.data);
        renderLocationChart(locations.data);
        updateTopViolators(topViolators.data);
    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}

function renderHourlyChart(data) {
    const ctx = document.getElementById('hourlyChart');
    
    if (charts.hourly) {
        charts.hourly.destroy();
    }

    charts.hourly = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(d => `${d.hour}:00`),
            datasets: [{
                label: 'Violations',
                data: data.map(d => d.count),
                backgroundColor: '#4f46e5'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true
        }
    });
}

function renderLocationChart(data) {
    const ctx = document.getElementById('locationChart');
    
    if (charts.location) {
        charts.location.destroy();
    }

    charts.location = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(d => d.location),
            datasets: [{
                label: 'Violations',
                data: data.map(d => d.count),
                backgroundColor: '#10b981'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            indexAxis: 'y'
        }
    });
}

function updateTopViolators(violators) {
    const tbody = document.querySelector('#top-violators-table tbody');
    tbody.innerHTML = violators.map(v => `
        <tr>
            <td><strong>${v.vehicle_number}</strong></td>
            <td>${v.violation_count}</td>
            <td>₹${v.total_fines.toLocaleString()}</td>
            <td>${formatDateTime(v.last_violation)}</td>
        </tr>
    `).join('');
}

// Form Handlers
function initFormHandlers() {
    document.getElementById('add-violation-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = new FormData(e.target);
        
        try {
            const response = await fetch(`${API_URL}/violations`, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                showNotification('Violation added successfully!', 'success');
                e.target.reset();
                switchView('violations');
            } else {
                showNotification(data.message || 'Error adding violation', 'error');
            }
        } catch (error) {
            console.error('Error adding violation:', error);
            showNotification('Error adding violation', 'error');
        }
    });

    // Filter handlers
    document.getElementById('filter-status')?.addEventListener('change', (e) => {
        currentFilters.status = e.target.value;
        loadViolations();
    });

    document.getElementById('filter-type')?.addEventListener('change', (e) => {
        currentFilters.violation_type = e.target.value;
        loadViolations();
    });

    document.getElementById('filter-date')?.addEventListener('change', (e) => {
        currentFilters.start_date = e.target.value;
        loadViolations();
    });
}

// Search Handler
function initSearchHandler() {
    let timeout;
    document.getElementById('search-input').addEventListener('input', (e) => {
        clearTimeout(timeout);
        timeout = setTimeout(() => {
            currentFilters.vehicle_number = e.target.value;
            loadViolations();
        }, 500);
    });
}

// Actions
async function viewViolation(id) {
    try {
        const response = await fetch(`${API_URL}/violations/${id}`);
        const data = await response.json();
        
        if (data.success) {
            showViolationModal(data.data);
        }
    } catch (error) {
        console.error('Error viewing violation:', error);
    }
}

async function deleteViolation(id) {
    if (!confirm('Are you sure you want to delete this violation?')) {
        return;
    }

    try {
        const response = await fetch(`${API_URL}/violations/${id}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (data.success) {
            showNotification('Violation deleted successfully', 'success');
            loadViolations(currentPage);
        }
    } catch (error) {
        console.error('Error deleting violation:', error);
        showNotification('Error deleting violation', 'error');
    }
}

function showViolationModal(violation) {
    const modal = document.getElementById('modal');
    const modalBody = document.getElementById('modal-body');
    
    modalBody.innerHTML = `
        <h2>Violation Details</h2>
        <div style="margin-top: 20px;">
            ${violation.image_path ? `<img src="${violation.image_path}" style="max-width: 100%; border-radius: 8px; margin-bottom: 20px;">` : ''}
            <p><strong>Vehicle Number:</strong> ${violation.vehicle_number}</p>
            <p><strong>Type:</strong> ${formatViolationType(violation.violation_type)}</p>
            <p><strong>Location:</strong> ${violation.location}</p>
            <p><strong>Time:</strong> ${formatDateTime(violation.timestamp)}</p>
            <p><strong>Confidence:</strong> ${violation.confidence_score}%</p>
            <p><strong>Fine:</strong> ₹${violation.fine_amount}</p>
            <p><strong>Status:</strong> <span class="status-badge status-${violation.status}">${violation.status}</span></p>
            ${violation.notes ? `<p><strong>Notes:</strong> ${violation.notes}</p>` : ''}
        </div>
    `;
    
    modal.classList.add('active');
    
    document.querySelector('.close').onclick = () => {
        modal.classList.remove('active');
    };
}

// Utilities
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-IN');
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
}

function formatViolationType(type) {
    return type.split('_').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

function showNotification(message, type = 'info') {
    // Simple alert for now - can be enhanced with a toast library
    alert(message);
}

function refreshData() {
    const activeView = document.querySelector('.nav-item.active').dataset.view;
    switchView(activeView);
    showNotification('Data refreshed!', 'success');
}
