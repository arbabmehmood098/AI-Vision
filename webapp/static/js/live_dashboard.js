// Live Analytics Dashboard JavaScript
class LiveDashboard {
    constructor() {
        this.isConnected = false;
        this.socket = null;
        this.charts = {};
        this.updateInterval = null;
        this.activityData = [];
        this.maxActivityItems = 50;
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.initializeCharts();
        this.startRealTimeUpdates();
        this.loadInitialData();
    }

    setupEventListeners() {
        // Time filter buttons
        document.querySelectorAll('.time-filter').forEach(button => {
            button.addEventListener('click', (e) => {
                this.setActiveTimeFilter(e.target);
                this.updateCharts(e.target.dataset.period);
            });
        });

        // Refresh button
        const refreshBtn = document.querySelector('.refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.refreshData();
            });
        }

        // Auto-refresh toggle
        const autoRefreshToggle = document.querySelector('.auto-refresh-toggle');
        if (autoRefreshToggle) {
            autoRefreshToggle.addEventListener('change', (e) => {
                if (e.target.checked) {
                    this.startAutoRefresh();
                } else {
                    this.stopAutoRefresh();
                }
            });
        }
    }

    initializeCharts() {
        // Initialize placeholder charts
        this.initializeActivityChart();
        this.initializeTrendChart();
        this.initializeDistributionChart();
    }

    initializeActivityChart() {
        const container = document.querySelector('.chart-container');
        if (container) {
            container.innerHTML = `
                <div class="chart-placeholder">
                    <i class="fas fa-chart-line" style="font-size: 3rem; color: var(--text-secondary); margin-bottom: 1rem;"></i>
                    <p>Real-time Activity Chart</p>
                    <small>Chart will be rendered here</small>
                </div>
            `;
        }
    }

    initializeTrendChart() {
        // Placeholder for trend chart
        console.log('Trend chart initialized');
    }

    initializeDistributionChart() {
        // Placeholder for distribution chart
        console.log('Distribution chart initialized');
    }

    setActiveTimeFilter(activeButton) {
        document.querySelectorAll('.time-filter').forEach(btn => {
            btn.classList.remove('active');
        });
        activeButton.classList.add('active');
    }

    updateCharts(period = '1h') {
        // Simulate chart updates based on time period
        console.log(`Updating charts for period: ${period}`);
        
        // Update activity chart
        this.updateActivityChart(period);
        
        // Update trend chart
        this.updateTrendChart(period);
    }

    updateActivityChart(period) {
        const container = document.querySelector('.chart-container');
        if (container) {
            // Simulate real-time data
            const data = this.generateMockData(period);
            container.innerHTML = `
                <div class="chart-placeholder">
                    <i class="fas fa-chart-line" style="font-size: 3rem; color: var(--primary-color); margin-bottom: 1rem;"></i>
                    <p>Activity Chart - ${period}</p>
                    <small>Data points: ${data.length}</small>
                </div>
            `;
        }
    }

    updateTrendChart(period) {
        console.log(`Trend chart updated for ${period}`);
    }

    generateMockData(period) {
        const dataPoints = {
            '1h': 60,
            '6h': 360,
            '24h': 1440,
            '7d': 10080
        };
        
        const points = dataPoints[period] || 60;
        return Array.from({ length: points }, (_, i) => ({
            time: new Date(Date.now() - (points - i) * 60000),
            value: Math.random() * 100
        }));
    }

    startRealTimeUpdates() {
        // Simulate real-time data updates
        this.updateInterval = setInterval(() => {
            this.updateMetrics();
            this.addActivityItem();
        }, 5000); // Update every 5 seconds
    }

    stopRealTimeUpdates() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
            this.updateInterval = null;
        }
    }

    updateMetrics() {
        // Update metric values with simulated real-time data
        const metrics = [
            { selector: '.face-count .metric-value', base: 45, variance: 10 },
            { selector: '.vehicle-count .metric-value', base: 23, variance: 5 },
            { selector: '.crowd-count .metric-value', base: 156, variance: 20 },
            { selector: '.anpr-count .metric-value', base: 12, variance: 3 },
            { selector: '.weapon-count .metric-value', base: 0, variance: 1 }
        ];

        metrics.forEach(metric => {
            const element = document.querySelector(metric.selector);
            if (element) {
                const currentValue = parseInt(element.textContent) || metric.base;
                const change = Math.floor((Math.random() - 0.5) * metric.variance);
                const newValue = Math.max(0, currentValue + change);
                
                // Animate the change
                this.animateValue(element, currentValue, newValue, 1000);
            }
        });

        // Update change indicators
        this.updateChangeIndicators();
    }

    animateValue(element, start, end, duration) {
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const current = Math.floor(start + (end - start) * progress);
            element.textContent = current;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    updateChangeIndicators() {
        document.querySelectorAll('.metric-change').forEach(change => {
            const isPositive = Math.random() > 0.5;
            const changeValue = Math.floor(Math.random() * 10) + 1;
            
            change.className = `metric-change ${isPositive ? 'positive' : 'negative'}`;
            change.innerHTML = `
                <i class="fas fa-arrow-${isPositive ? 'up' : 'down'}"></i>
                ${changeValue}%
            `;
        });
    }

    addActivityItem() {
        const activities = [
            { type: 'detection', description: 'Face detected in Camera 1', icon: 'fas fa-user-circle' },
            { type: 'detection', description: 'Vehicle detected in Camera 2', icon: 'fas fa-car' },
            { type: 'count', description: 'Crowd count updated: 156 people', icon: 'fas fa-users' },
            { type: 'alert', description: 'High density alert in Zone A', icon: 'fas fa-exclamation-triangle' },
            { type: 'detection', description: 'License plate recognized', icon: 'fas fa-id-card' },
            { type: 'count', description: 'Vehicle count: 23 vehicles', icon: 'fas fa-car' }
        ];

        const randomActivity = activities[Math.floor(Math.random() * activities.length)];
        const activityItem = {
            ...randomActivity,
            time: new Date(),
            id: Date.now()
        };

        this.activityData.unshift(activityItem);
        
        // Keep only the latest items
        if (this.activityData.length > this.maxActivityItems) {
            this.activityData = this.activityData.slice(0, this.maxActivityItems);
        }

        this.updateActivityList();
    }

    updateActivityList() {
        const activityList = document.querySelector('.activity-list');
        if (!activityList) return;

        activityList.innerHTML = this.activityData.map(activity => `
            <div class="activity-item" data-id="${activity.id}">
                <div class="activity-icon ${activity.type}">
                    <i class="${activity.icon}"></i>
                </div>
                <div class="activity-content">
                    <div class="activity-description">${activity.description}</div>
                    <div class="activity-time">${this.formatTime(activity.time)}</div>
                </div>
            </div>
        `).join('');
    }

    formatTime(date) {
        const now = new Date();
        const diff = now - date;
        const minutes = Math.floor(diff / 60000);
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(diff / 86400000);

        if (minutes < 1) return 'Just now';
        if (minutes < 60) return `${minutes}m ago`;
        if (hours < 24) return `${hours}h ago`;
        return `${days}d ago`;
    }

    loadInitialData() {
        // Load initial activity data
        for (let i = 0; i < 10; i++) {
            this.addActivityItem();
        }

        // Set default time filter
        const defaultFilter = document.querySelector('.time-filter[data-period="1h"]');
        if (defaultFilter) {
            this.setActiveTimeFilter(defaultFilter);
        }
    }

    refreshData() {
        // Show loading state
        const refreshBtn = document.querySelector('.refresh-btn');
        if (refreshBtn) {
            const originalText = refreshBtn.innerHTML;
            refreshBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Refreshing...';
            refreshBtn.disabled = true;

            // Simulate refresh delay
            setTimeout(() => {
                refreshBtn.innerHTML = originalText;
                refreshBtn.disabled = false;
                this.updateMetrics();
                this.updateCharts();
            }, 2000);
        }
    }

    startAutoRefresh() {
        console.log('Auto-refresh started');
        // Auto-refresh is already handled by the real-time updates
    }

    stopAutoRefresh() {
        console.log('Auto-refresh stopped');
        this.stopRealTimeUpdates();
    }

    // WebSocket connection methods (for future real-time implementation)
    connectWebSocket() {
        if (this.socket) {
            this.socket.disconnect();
        }

        this.socket = io();
        
        this.socket.on('connect', () => {
            this.isConnected = true;
            this.updateConnectionStatus(true);
            console.log('Connected to server');
        });

        this.socket.on('disconnect', () => {
            this.isConnected = false;
            this.updateConnectionStatus(false);
            console.log('Disconnected from server');
        });

        this.socket.on('analytics_update', (data) => {
            this.handleAnalyticsUpdate(data);
        });

        this.socket.on('activity_update', (data) => {
            this.handleActivityUpdate(data);
        });
    }

    updateConnectionStatus(connected) {
        const statusIndicator = document.querySelector('.status-indicator');
        if (statusIndicator) {
            statusIndicator.className = `status-indicator ${connected ? '' : 'offline'}`;
            statusIndicator.querySelector('.status-text').textContent = 
                connected ? 'Live' : 'Offline';
        }
    }

    handleAnalyticsUpdate(data) {
        // Handle real-time analytics updates from server
        console.log('Analytics update received:', data);
        
        // Update metrics with real data
        Object.keys(data.metrics).forEach(metric => {
            const element = document.querySelector(`.${metric} .metric-value`);
            if (element) {
                element.textContent = data.metrics[metric];
            }
        });
    }

    handleActivityUpdate(data) {
        // Handle real-time activity updates from server
        console.log('Activity update received:', data);
        
        this.activityData.unshift({
            ...data,
            time: new Date(),
            id: Date.now()
        });

        if (this.activityData.length > this.maxActivityItems) {
            this.activityData = this.activityData.slice(0, this.maxActivityItems);
        }

        this.updateActivityList();
    }

    // Cleanup method
    destroy() {
        this.stopRealTimeUpdates();
        if (this.socket) {
            this.socket.disconnect();
        }
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.liveDashboard = new LiveDashboard();
    
    // Handle page visibility changes
    document.addEventListener('visibilitychange', () => {
        if (document.hidden) {
            window.liveDashboard.stopRealTimeUpdates();
        } else {
            window.liveDashboard.startRealTimeUpdates();
        }
    });
});

// Handle page unload
window.addEventListener('beforeunload', () => {
    if (window.liveDashboard) {
        window.liveDashboard.destroy();
    }
});
