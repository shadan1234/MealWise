// Configuration
const API_URL = 'http://localhost:8002/api';
let token = localStorage.getItem('access_token');
let wasteChartInstance = null;

// Initialize
window.onload = () => {
    if (token) {
        showDashboard();
        loadAllData();
    }
};

// --- Authentication ---
async function login() {
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    const formData = new URLSearchParams();
    formData.append('username', email); // OAuth2 Dependency expects 'username'
    formData.append('password', password);

    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            token = data.access_token;
            localStorage.setItem('access_token', token);
            showDashboard();
            loadAllData();
        } else {
            alert('Login failed. Please ensure you use an Admin account (e.g. admin@mealwise.com / admin123).');
        }
    } catch (e) {
        console.error('Login Error:', e);
    }
}

function logout() {
    localStorage.removeItem('access_token');
    token = null;
    document.getElementById('dashboard-content').style.display = 'none';
    document.getElementById('login-form').style.display = 'flex';
    document.getElementById('logout-form').style.display = 'none';
}

function showDashboard() {
    document.getElementById('login-form').style.display = 'none';
    document.getElementById('logout-form').style.display = 'block';
    document.getElementById('dashboard-content').style.display = 'block';
}

// --- Data Fetching ---
async function loadAllData() {
    try {
        await Promise.all([
            fetchDashboardData(),
            fetchWasteTrend(),
            fetchAccuracy()
        ]);
    } catch (e) {
        if (e.message.includes('401')) {
            logout(); // Token expired
            alert("Session expired. Please log in again.");
        }
    }
}

async function fetchWithAuth(endpoint) {
    const res = await fetch(`${API_URL}${endpoint}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.status === 401) throw new Error('401 Unauthorized');
    return res.json();
}

async function fetchDashboardData() {
    const data = await fetchWithAuth('/analytics/dashboard');
    
    // Update KPI Cards
    document.getElementById('stat-money').innerText = `₹${data.this_month.estimated_money_saved.toLocaleString()}`;
    document.getElementById('stat-food').innerText = `${data.this_month.total_food_saved_kg} kg`;
    document.getElementById('stat-waste').innerText = `${data.today.avg_waste_today_pct}%`;
    
    // Update Quick Stats
    document.getElementById('qs-meals').innerText = data.today.meals_served;
    document.getElementById('qs-optouts').innerText = data.today.total_optouts_today;
    document.getElementById('qs-popular').innerText = data.this_week.most_popular_dish || 'N/A';
    document.getElementById('qs-unpopular').innerText = data.this_week.least_popular_dish || 'N/A';
}

async function fetchAccuracy() {
    const data = await fetchWithAuth('/analytics/prediction-accuracy');
    // Display the percentage of time the ML model was within 10% error
    document.getElementById('stat-accuracy').innerText = `${data.within_10pct_accuracy}%`;
}

async function fetchWasteTrend() {
    const responseData = await fetchWithAuth('/analytics/waste-trend?days=30');
    const data = responseData.data;

    const labels = data.map(d => d.date);
    const values = data.map(d => d.waste_pct);

    renderChart(labels, values);
}

// --- Chart Rendering ---
function renderChart(labels, data) {
    const ctx = document.getElementById('wasteChart').getContext('2d');
    
    if (wasteChartInstance) {
        wasteChartInstance.destroy();
    }

    // Beautiful glowing gradient
    let gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(56, 189, 248, 0.5)'); 
    gradient.addColorStop(1, 'rgba(56, 189, 248, 0.0)');

    wasteChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Waste %',
                data: data,
                borderColor: '#38bdf8',
                backgroundColor: gradient,
                borderWidth: 3,
                tension: 0.4, // Creates the smooth curves
                fill: true,
                pointBackgroundColor: '#0f172a',
                pointBorderColor: '#38bdf8',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleFont: { size: 14 },
                    bodyFont: { size: 14 },
                    padding: 12,
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}
