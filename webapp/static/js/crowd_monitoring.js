// Crowd Monitoring Page JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize variables
    let video = document.getElementById('videoFeed');
    let canvas = document.getElementById('canvas');
    let ctx = canvas.getContext('2d');
    let stream = null;
    let isMonitoring = false;
    let detectionInterval = null;
    let densityChart = null;
    let currentMode = 'low_density';
    
    // UI Elements
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const resetBtn = document.getElementById('resetBtn');
    const exportLogBtn = document.getElementById('exportLog');
    const clearLogBtn = document.getElementById('clearLog');
    const toggleSettingsBtn = document.getElementById('toggleSettings');
    const settingsContent = document.getElementById('settingsContent');
    const lowDensityBtn = document.getElementById('lowDensityBtn');
    const highDensityBtn = document.getElementById('highDensityBtn');
    
    // Status elements
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const crowdCount = document.getElementById('crowdCount');
    const densityLevel = document.getElementById('densityLevel');
    const currentPeople = document.getElementById('currentPeople');
    const peakPeople = document.getElementById('peakPeople');
    const densityStatus = document.getElementById('densityStatus');
    const alertCount = document.getElementById('alertCount');
    const crowdLog = document.getElementById('crowdLog');
    const densityZones = document.getElementById('densityZones');
    
    // Settings elements
    const detectionSensitivity = document.getElementById('detectionSensitivity');
    const sensitivityValue = document.getElementById('sensitivityValue');
    const minPersonSize = document.getElementById('minPersonSize');
    const minSizeValue = document.getElementById('minSizeValue');
    const densityThreshold = document.getElementById('densityThreshold');
    const thresholdValue = document.getElementById('thresholdValue');
    const enableDensityZones = document.getElementById('enableDensityZones');
    const enableHeatmap = document.getElementById('enableHeatmap');
    const enableAlerts = document.getElementById('enableAlerts');
    
    // Statistics and data
    let crowdStats = {
        totalCount: 0,
        currentCount: 0,
        peakCount: 0,
        alertCount: 0,
        densityHistory: [],
        crowdLog: [],
        startTime: null
    };
    
    // Initialize the page
    initializePage();
    
    function initializePage() {
        addEventListeners();
        updateSettingsDisplay();
        initializeChart();
        logMessage('Crowd monitoring system initialized');
    }
    
    function addEventListeners() {
        // Button events
        startBtn.addEventListener('click', startMonitoring);
        stopBtn.addEventListener('click', stopMonitoring);
        resetBtn.addEventListener('click', resetCount);
        exportLogBtn.addEventListener('click', exportLog);
        clearLogBtn.addEventListener('click', clearLog);
        toggleSettingsBtn.addEventListener('click', toggleSettings);
        
        // Mode selection
        lowDensityBtn.addEventListener('click', () => setMode('low_density'));
        highDensityBtn.addEventListener('click', () => setMode('high_density'));
        
        // Settings events
        detectionSensitivity.addEventListener('input', updateSettingsDisplay);
        minPersonSize.addEventListener('input', updateSettingsDisplay);
        densityThreshold.addEventListener('input', updateSettingsDisplay);
        
        // Keyboard shortcuts
        document.addEventListener('keydown', handleKeyboard);
    }
    
    function handleKeyboard(e) {
        if (e.code === 'Space' && !isMonitoring) {
            e.preventDefault();
            startMonitoring();
        } else if (e.code === 'Escape' && isMonitoring) {
            stopMonitoring();
        } else if (e.code === 'KeyR' && isMonitoring) {
            resetCount();
        } else if (e.code === 'KeyL') {
            setMode('low_density');
        } else if (e.code === 'KeyH') {
            setMode('high_density');
        }
    }
    
    function setMode(mode) {
        currentMode = mode;
        
        // Update button states
        lowDensityBtn.classList.toggle('active', mode === 'low_density');
        highDensityBtn.classList.toggle('active', mode === 'high_density');
        
        // Update density level display
        const modeText = mode === 'low_density' ? 'Low Density' : 'High Density';
        densityLevel.textContent = `Mode: ${modeText}`;
        
        logMessage(`Switched to ${modeText} mode`);
    }
    
    async function startMonitoring() {
        try {
            updateStatus('warning', 'Starting camera...');
            logMessage('Requesting camera access...');
            
            // Request camera access
            stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: 'environment' // Use back camera for crowd monitoring
                }
            });
            
            video.srcObject = stream;
            
            video.addEventListener('loadedmetadata', () => {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                
                isMonitoring = true;
                crowdStats.startTime = new Date();
                startBtn.disabled = true;
                stopBtn.disabled = false;
                resetBtn.disabled = false;
                
                updateStatus('success', 'Monitoring crowd');
                logMessage('Crowd monitoring started successfully');
                
                // Start crowd detection
                startCrowdDetection();
            });
            
        } catch (error) {
            console.error('Error accessing camera:', error);
            updateStatus('error', 'Camera access denied');
            logMessage('Error: ' + error.message);
            showNotification('Camera access denied. Please allow camera permissions.', 'error');
        }
    }
    
    function stopMonitoring() {
        isMonitoring = false;
        
        if (detectionInterval) {
            clearInterval(detectionInterval);
            detectionInterval = null;
        }
        
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }
        
        video.srcObject = null;
        
        startBtn.disabled = false;
        stopBtn.disabled = true;
        resetBtn.disabled = true;
        
        updateStatus('success', 'Ready');
        logMessage('Crowd monitoring stopped');
    }
    
    function startCrowdDetection() {
        detectionInterval = setInterval(() => {
            if (video.readyState === video.HAVE_ENOUGH_DATA) {
                detectCrowd();
            }
        }, 100); // 10 FPS for better performance
    }
    
    function detectCrowd() {
        const startTime = performance.now();
        
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Simulate crowd detection (in real implementation, this would use WebRTC or WebSocket)
        const detectedPeople = simulateCrowdDetection();
        
        const endTime = performance.now();
        const processingTimeMs = Math.round(endTime - startTime);
        
        // Update statistics
        updateCrowdStats(detectedPeople, processingTimeMs);
        
        // Draw detection results on canvas
        drawCrowdDetection(detectedPeople);
        
        // Update density zones
        updateDensityZones(detectedPeople);
    }
    
    function simulateCrowdDetection() {
        // This is a simulation - in real implementation, this would be actual crowd detection
        const numPeople = Math.floor(Math.random() * 15); // 0-14 people
        const people = [];
        
        for (let i = 0; i < numPeople; i++) {
            people.push({
                x: Math.random() * (canvas.width - 80),
                y: Math.random() * (canvas.height - 120),
                width: 60 + Math.random() * 40,
                height: 100 + Math.random() * 40,
                confidence: 0.6 + Math.random() * 0.4,
                density: Math.random() > 0.7 ? 'high' : Math.random() > 0.4 ? 'medium' : 'low'
            });
        }
        
        return people;
    }
    
    function drawCrowdDetection(people) {
        // Clear previous drawings
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Draw people bounding boxes
        people.forEach((person, index) => {
            const color = getDensityColor(person.density);
            
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.strokeRect(person.x, person.y, person.width, person.height);
            
            // Draw label
            ctx.fillStyle = color;
            ctx.font = '14px Inter, sans-serif';
            const label = `Person ${index + 1} (${Math.round(person.confidence * 100)}%)`;
            ctx.fillText(label, person.x, person.y - 10);
            
            // Draw density indicator
            if (person.density === 'high') {
                ctx.fillStyle = 'rgba(239, 68, 68, 0.3)';
                ctx.fillRect(person.x, person.y, person.width, person.height);
            }
        });
    }
    
    function getDensityColor(density) {
        switch (density) {
            case 'low': return '#10b981';
            case 'medium': return '#f59e0b';
            case 'high': return '#ef4444';
            default: return '#6366f1';
        }
    }
    
    function updateDensityZones(people) {
        if (!enableDensityZones.checked) {
            densityZones.innerHTML = '';
            return;
        }
        
        // Clear existing zones
        densityZones.innerHTML = '';
        
        // Create density zones based on people distribution
        const zones = calculateDensityZones(people);
        
        zones.forEach(zone => {
            const zoneElement = document.createElement('div');
            zoneElement.className = `density-zone ${zone.density}`;
            zoneElement.style.cssText = `
                left: ${zone.x}px;
                top: ${zone.y}px;
                width: ${zone.width}px;
                height: ${zone.height}px;
            `;
            densityZones.appendChild(zoneElement);
        });
    }
    
    function calculateDensityZones(people) {
        const zones = [];
        const zoneSize = 150;
        
        // Divide the canvas into zones
        for (let x = 0; x < canvas.width; x += zoneSize) {
            for (let y = 0; y < canvas.height; y += zoneSize) {
                const peopleInZone = people.filter(person => 
                    person.x >= x && person.x < x + zoneSize &&
                    person.y >= y && person.y < y + zoneSize
                );
                
                if (peopleInZone.length > 0) {
                    const density = peopleInZone.length > 5 ? 'high' : 
                                   peopleInZone.length > 2 ? 'medium' : 'low';
                    
                    zones.push({
                        x, y,
                        width: zoneSize,
                        height: zoneSize,
                        density,
                        count: peopleInZone.length
                    });
                }
            }
        }
        
        return zones;
    }
    
    function updateCrowdStats(people, processingTime) {
        const peopleCount = people.length;
        
        // Update current count
        crowdStats.currentCount = peopleCount;
        document.getElementById('crowdCount').textContent = `People: ${peopleCount}`;
        document.getElementById('currentPeople').textContent = peopleCount;
        
        // Update peak count
        crowdStats.peakCount = Math.max(crowdStats.peakCount, peopleCount);
        document.getElementById('peakPeople').textContent = crowdStats.peakCount;
        
        // Determine density level
        const threshold = parseInt(densityThreshold.value);
        let densityLevel = 'Low';
        let densityStatus = 'low';
        
        if (peopleCount > threshold * 1.5) {
            densityLevel = 'High';
            densityStatus = 'high';
        } else if (peopleCount > threshold) {
            densityLevel = 'Medium';
            densityStatus = 'medium';
        }
        
        document.getElementById('densityStatus').textContent = densityLevel;
        document.getElementById('densityStatus').className = `stat-value density-${densityStatus}`;
        
        // Check for alerts
        if (peopleCount > threshold && enableAlerts.checked) {
            crowdStats.alertCount++;
            document.getElementById('alertCount').textContent = crowdStats.alertCount;
            
            if (peopleCount > threshold * 1.5) {
                showNotification(`High crowd density detected: ${peopleCount} people`, 'error');
            } else {
                showNotification(`Medium crowd density detected: ${peopleCount} people`, 'warning');
            }
        }
        
        // Log crowd detection
        if (peopleCount > 0) {
            const timestamp = new Date().toLocaleTimeString();
            const logEntry = {
                time: timestamp,
                count: peopleCount,
                density: densityLevel,
                mode: currentMode
            };
            
            crowdStats.crowdLog.push(logEntry);
            addLogEntry(logEntry);
            
            // Update density history for chart
            updateDensityHistory(peopleCount, densityLevel);
        }
    }
    
    function addLogEntry(entry) {
        const logElement = document.createElement('div');
        logElement.className = 'log-entry';
        
        logElement.innerHTML = `
            <span class="log-time">${entry.time}</span>
            <span class="log-details">${entry.count} people detected (${entry.density} density, ${entry.mode} mode)</span>
        `;
        
        crowdLog.insertBefore(logElement, crowdLog.firstChild);
        
        // Keep only last 100 entries
        while (crowdLog.children.length > 100) {
            crowdLog.removeChild(crowdLog.lastChild);
        }
    }
    
    function updateDensityHistory(peopleCount, densityLevel) {
        const now = new Date();
        const hour = now.getHours();
        
        // Find or create hourly data entry
        let hourlyEntry = crowdStats.densityHistory.find(entry => entry.hour === hour);
        if (!hourlyEntry) {
            hourlyEntry = { 
                hour, 
                low: 0, 
                medium: 0, 
                high: 0, 
                total: 0,
                timestamp: now 
            };
            crowdStats.densityHistory.push(hourlyEntry);
        }
        
        hourlyEntry.total += peopleCount;
        hourlyEntry[densityLevel.toLowerCase()]++;
        hourlyEntry.timestamp = now;
        
        // Keep only last 24 hours
        crowdStats.densityHistory = crowdStats.densityHistory.filter(entry => 
            (now - entry.timestamp) < 24 * 60 * 60 * 1000
        );
        
        // Update chart
        updateChart();
    }
    
    function resetCount() {
        crowdStats = {
            totalCount: 0,
            currentCount: 0,
            peakCount: 0,
            alertCount: 0,
            densityHistory: [],
            crowdLog: [],
            startTime: new Date()
        };
        
        document.getElementById('currentPeople').textContent = '0';
        document.getElementById('peakPeople').textContent = '0';
        document.getElementById('alertCount').textContent = '0';
        document.getElementById('crowdCount').textContent = 'People: 0';
        document.getElementById('densityStatus').textContent = 'Low';
        document.getElementById('densityStatus').className = 'stat-value density-low';
        
        // Clear log
        crowdLog.innerHTML = '<div class="log-entry"><span class="log-time">Count reset</span></div>';
        
        // Reset chart
        updateChart();
        
        logMessage('Crowd count reset');
        showNotification('Crowd count reset successfully!', 'success');
    }
    
    function exportLog() {
        if (crowdStats.crowdLog.length === 0) {
            showNotification('No data to export', 'warning');
            return;
        }
        
        const csvContent = [
            'Time,People Count,Density Level,Mode',
            ...crowdStats.crowdLog.map(entry => 
                `${entry.time},${entry.count},${entry.density},${entry.mode}`
            )
        ].join('\n');
        
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `crowd-log-${new Date().toISOString().slice(0, 10)}.csv`;
        link.click();
        
        logMessage('Crowd log exported');
        showNotification('Crowd log exported successfully!', 'success');
    }
    
    function clearLog() {
        crowdStats.crowdLog = [];
        crowdLog.innerHTML = '<div class="log-entry"><span class="log-time">Log cleared</span></div>';
        
        logMessage('Crowd log cleared');
        showNotification('Crowd log cleared successfully!', 'success');
    }
    
    function toggleSettings() {
        const isActive = settingsContent.classList.contains('active');
        settingsContent.classList.toggle('active');
        
        const icon = toggleSettingsBtn.querySelector('i');
        icon.className = isActive ? 'fas fa-chevron-down' : 'fas fa-chevron-up';
    }
    
    function updateSettingsDisplay() {
        sensitivityValue.textContent = detectionSensitivity.value;
        minSizeValue.textContent = minPersonSize.value + 'px';
        thresholdValue.textContent = densityThreshold.value + ' people';
    }
    
    function initializeChart() {
        const ctx = document.getElementById('densityChart').getContext('2d');
        densityChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Low Density', 'Medium Density', 'High Density'],
                datasets: [{
                    data: [0, 0, 0],
                    backgroundColor: [
                        '#10b981',
                        '#f59e0b',
                        '#ef4444'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#cbd5e1',
                            padding: 20
                        }
                    }
                }
            }
        });
    }
    
    function updateChart() {
        if (!densityChart) return;
        
        // Calculate density distribution from history
        const totalEntries = crowdStats.densityHistory.length;
        if (totalEntries === 0) {
            densityChart.data.datasets[0].data = [0, 0, 0];
            densityChart.update();
            return;
        }
        
        const lowCount = crowdStats.densityHistory.reduce((sum, entry) => sum + entry.low, 0);
        const mediumCount = crowdStats.densityHistory.reduce((sum, entry) => sum + entry.medium, 0);
        const highCount = crowdStats.densityHistory.reduce((sum, entry) => sum + entry.high, 0);
        
        densityChart.data.datasets[0].data = [lowCount, mediumCount, highCount];
        densityChart.update();
    }
    
    function updateStatus(type, message) {
        statusDot.className = `status-dot ${type}`;
        statusText.textContent = message;
    }
    
    function logMessage(message) {
        const timestamp = new Date().toLocaleTimeString();
        console.log(`[${timestamp}] ${message}`);
    }
    
    function showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
            <span>${message}</span>
        `;
        
        // Add styles
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#6366f1'};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            z-index: 1000;
            animation: slideIn 0.3s ease;
        `;
        
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
    
    // Add CSS animations
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        @keyframes slideOut {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
        .density-low { color: #10b981; }
        .density-medium { color: #f59e0b; }
        .density-high { color: #ef4444; }
    `;
    document.head.appendChild(style);
    
    // Cleanup on page unload
    window.addEventListener('beforeunload', () => {
        if (isMonitoring) {
            stopMonitoring();
        }
    });
});
