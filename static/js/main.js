/**
 * Toggles the sidebar menu.
 */
window.addEventListener('DOMContentLoaded', event => {
    const menuToggle = document.body.querySelector('#menu-toggle');
    if (menuToggle) {
        menuToggle.addEventListener('click', event => {
            event.preventDefault();
            document.body.classList.toggle('sb-sidenav-toggled'); // A class to handle state if needed
            const wrapper = document.getElementById('wrapper');
            wrapper.classList.toggle('toggled');
        });
    }
});

/**
 * Shows a Bootstrap toast notification.
 * @param {string} message The message to display.
 * @param {string} type 'success', 'danger', 'warning', 'info'.
 */
function showToast(message, type = 'info') {
    const toastContainer = document.querySelector('.toast-container');
    const toastId = 'toast-' + Math.random().toString(36).substr(2, 9);
    const toastHtml = `
        <div id="${toastId}" class="toast align-items-center text-white bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    const toastEl = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastEl, { delay: 5000 });
    toast.show();
    toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
}

/**
 * Shows a confirmation modal.
 * @param {object} options - The options for the modal.
 * @param {string} options.title - The title of the modal.
 * @param {string} options.body - The body text of the modal.
 * @param {string} options.confirmButtonText - The text for the confirm button.
 * @param {string} options.confirmButtonClass - The Bootstrap class for the confirm button (e.g., 'btn-danger').
 * @param {function} options.onConfirm - The function to execute when confirmed.
 */
let confirmModalInstance = null;
function showConfirmModal({ title, body, confirmButtonText = 'Confirm', confirmButtonClass = 'btn-primary', onConfirm }) {
    if (!confirmModalInstance) {
        confirmModalInstance = new bootstrap.Modal(document.getElementById('confirmModal'));
    }

    const modalTitle = document.getElementById('confirmModalTitle');
    const modalBody = document.getElementById('confirmModalBody');
    const confirmBtn = document.getElementById('confirmModalButton');

    modalTitle.textContent = title;
    modalBody.textContent = body;
    confirmBtn.textContent = confirmButtonText;
    confirmBtn.className = `btn ${confirmButtonClass}`;

    // Clone and replace the button to remove old event listeners
    const newConfirmBtn = confirmBtn.cloneNode(true);
    confirmBtn.parentNode.replaceChild(newConfirmBtn, confirmBtn);

    newConfirmBtn.addEventListener('click', () => {
        onConfirm();
        confirmModalInstance.hide();
    });

    confirmModalInstance.show();
}

// Dashboard Charts and Real-time Updates
let revenueChart = null;
let performanceChart = null;

/**
 * Initialize dashboard charts
 */
function initializeDashboardCharts() {
    // Revenue Chart
    const revenueCtx = document.getElementById('revenueChart');
    if (revenueCtx) {
        revenueChart = new Chart(revenueCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Revenue',
                    data: [],
                    borderColor: '#4e73df',
                    backgroundColor: 'rgba(78, 115, 223, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.3
                }, {
                    label: 'Profit',
                    data: [],
                    borderColor: '#1cc88a',
                    backgroundColor: 'rgba(28, 200, 138, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.3
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toFixed(2);
                            }
                        }
                    }
                }
            }
        });
    }

    // Performance Chart
    const performanceCtx = document.getElementById('performanceChart');
    if (performanceCtx) {
        performanceChart = new Chart(performanceCtx, {
            type: 'doughnut',
            data: {
                labels: ['Revenue', 'Profit', 'Orders'],
                datasets: [{
                    data: [0, 0, 0],
                    backgroundColor: ['#4e73df', '#1cc88a', '#36b9cc'],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }
}

/**
 * Update dashboard statistics
 */
function updateDashboardStats() {
    fetch('/api/dashboard/stats')
        .then(response => response.json())
        .then(data => {
            // Update performance chart
            if (performanceChart) {
                performanceChart.data.datasets[0].data = [
                    data.total_revenue,
                    data.total_profit,
                    data.total_orders
                ];
                performanceChart.update();
            }

            // Update revenue chart with time-based data
            updateRevenueChart(data);

            showToast('Dashboard statistics updated successfully', 'success');
        })
        .catch(error => {
            console.error('Error updating dashboard stats:', error);
            showToast('Failed to update dashboard statistics', 'danger');
        });
}

/**
 * Update revenue chart with time-based data
 */
function updateRevenueChart(data) {
    if (!revenueChart) return;

    const period = document.getElementById('chart-period')?.value || '30';
    
    // Generate sample time-based data (in real implementation, this would come from the API)
    const days = parseInt(period);
    const labels = [];
    const revenueData = [];
    const profitData = [];
    
    for (let i = days - 1; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        labels.push(date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
        
        // Generate sample data based on current stats
        const dailyRevenue = (data.total_revenue / days) * (0.5 + Math.random());
        const dailyProfit = (data.total_profit / days) * (0.5 + Math.random());
        
        revenueData.push(dailyRevenue);
        profitData.push(dailyProfit);
    }
    
    revenueChart.data.labels = labels;
    revenueChart.data.datasets[0].data = revenueData;
    revenueChart.data.datasets[1].data = profitData;
    revenueChart.update();
}

// Initialize charts when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts if we're on the dashboard page
    if (document.getElementById('revenueChart')) {
        initializeDashboardCharts();
        
        // Set up refresh button
        const refreshBtn = document.getElementById('refresh-stats');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', updateDashboardStats);
        }
        
        // Set up chart period selector
        const chartPeriod = document.getElementById('chart-period');
        if (chartPeriod) {
            chartPeriod.addEventListener('change', function() {
                updateDashboardStats();
            });
        }
        
        // Auto-refresh every 5 minutes
        setInterval(updateDashboardStats, 300000);
    }
});