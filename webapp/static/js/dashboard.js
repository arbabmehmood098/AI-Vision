// Dashboard JavaScript - Smart Eye AI Vision Platform

document.addEventListener('DOMContentLoaded', function() {
    // Initialize dashboard
    initializeDashboard();
    
    // Add event listeners
    addEventListeners();
    
    // Start real-time updates
    startRealTimeUpdates();
});

function initializeDashboard() {
    console.log('🚀 Smart Eye Dashboard Initialized');
    
    // Add loading animations
    addLoadingAnimations();
    
    // Initialize stats
    updateStats();
}

function addEventListeners() {
    // Feature card click handlers
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach(card => {
        card.addEventListener('click', function() {
            const url = this.getAttribute('onclick').match(/href='([^']+)'/)[1];
            navigateToFeature(url);
        });
    });
    
    // Navigation menu active state
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', function() {
            // Remove active class from all links
            navLinks.forEach(l => l.parentElement.classList.remove('active'));
            // Add active class to clicked link
            this.parentElement.classList.add('active');
        });
    });
}

function navigateToFeature(url) {
    // Add loading animation
    showLoadingAnimation();
    
    // Navigate to feature page
    setTimeout(() => {
        window.location.href = url;
    }, 300);
}

function showLoadingAnimation() {
    // Create loading overlay
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.innerHTML = `
        <div class="loading-content">
            <div class="loading-spinner"></div>
            <p>Loading Feature...</p>
        </div>
    `;
    
    document.body.appendChild(overlay);
    
    // Remove after animation
    setTimeout(() => {
        overlay.remove();
    }, 300);
}

function addLoadingAnimations() {
    // Add staggered animation to stat cards
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
    });
    
    // Add staggered animation to feature cards
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
    });
}

function updateStats() {
    // Simulate real-time stats updates
    setInterval(() => {
        updateRandomStats();
    }, 5000);
}

function updateRandomStats() {
    // Update face detection count
    const faceCount = document.getElementById('faceCount');
    if (faceCount) {
        const currentCount = parseInt(faceCount.textContent);
        const newCount = Math.max(0, currentCount + Math.floor(Math.random() * 3) - 1);
        faceCount.textContent = newCount;
    }
    
    // Update vehicle count
    const vehicleCount = document.querySelector('.stat-card:nth-child(2) .stat-number');
    if (vehicleCount) {
        const currentCount = parseInt(vehicleCount.textContent);
        const newCount = Math.max(0, currentCount + Math.floor(Math.random() * 2) - 1);
        vehicleCount.textContent = newCount;
    }
    
    // Update crowd density
    const crowdCount = document.querySelector('.stat-card:nth-child(3) .stat-number');
    if (crowdCount) {
        const currentCount = parseInt(crowdCount.textContent);
        const newCount = Math.max(0, currentCount + Math.floor(Math.random() * 5) - 2);
        crowdCount.textContent = newCount;
    }
    
    // Update security alerts
    const securityCount = document.querySelector('.stat-card:nth-child(4) .stat-number');
    if (securityCount) {
        const currentCount = parseInt(securityCount.textContent);
        const newCount = Math.max(0, currentCount + Math.floor(Math.random() * 2));
        securityCount.textContent = newCount;
    }
}

function startRealTimeUpdates() {
    // Update system status
    updateSystemStatus();
    
    // Update feature statuses
    updateFeatureStatuses();
}

function updateSystemStatus() {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-indicator span');
    
    if (statusDot && statusText) {
        // Simulate status changes
        setInterval(() => {
            const isOnline = Math.random() > 0.1; // 90% chance of being online
            
            if (isOnline) {
                statusDot.className = 'status-dot online';
                statusText.textContent = 'System Online';
            } else {
                statusDot.className = 'status-dot offline';
                statusText.textContent = 'System Offline';
            }
        }, 10000); // Update every 10 seconds
    }
}

function updateFeatureStatuses() {
    const featureStatuses = document.querySelectorAll('.feature-status');
    
    featureStatuses.forEach(status => {
        // Simulate feature status changes
        setInterval(() => {
            const isReady = Math.random() > 0.05; // 95% chance of being ready
            
            if (isReady) {
                status.className = 'feature-status online';
                status.textContent = 'Ready';
            } else {
                status.className = 'feature-status offline';
                status.textContent = 'Processing';
            }
        }, 15000); // Update every 15 seconds
    });
}

// Add smooth scrolling for better UX
function smoothScrollTo(element) {
    element.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });
}

// Add keyboard navigation
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        // Close any open modals or overlays
        const overlays = document.querySelectorAll('.loading-overlay');
        overlays.forEach(overlay => overlay.remove());
    }
});

// Add touch support for mobile
if ('ontouchstart' in window) {
    document.addEventListener('touchstart', function() {
        // Add touch feedback
        document.body.classList.add('touch-device');
    });
}

// Performance monitoring
function monitorPerformance() {
    if ('performance' in window) {
        const perfData = performance.getEntriesByType('navigation')[0];
        console.log('Page Load Time:', perfData.loadEventEnd - perfData.loadEventStart, 'ms');
    }
}

// Initialize performance monitoring
window.addEventListener('load', monitorPerformance);

// Add CSS for loading overlay
const style = document.createElement('style');
style.textContent = `
    .loading-overlay {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(15, 23, 42, 0.9);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 9999;
        animation: fadeIn 0.3s ease-out;
    }
    
    .loading-content {
        text-align: center;
        color: white;
    }
    
    .loading-spinner {
        width: 50px;
        height: 50px;
        border: 3px solid rgba(255, 255, 255, 0.3);
        border-top: 3px solid white;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin: 0 auto 1rem;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    .touch-device .feature-card {
        cursor: pointer;
    }
    
    .touch-device .feature-card:active {
        transform: scale(0.98);
    }
`;

document.head.appendChild(style);
