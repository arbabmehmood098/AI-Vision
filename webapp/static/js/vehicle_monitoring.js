// Vehicle Monitoring Page JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize variables
    let video = document.getElementById('videoFeed');
    let canvas = document.getElementById('canvas');
    let ctx = canvas.getContext('2d');
    let stream = null;
    let isMonitoring = false;
    let detectionInterval = null;
    let trafficChart = null;
    
    // UI Elements
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const resetBtn = document.getElementById('resetBtn');
    const exportLogBtn = document.getElementById('exportLog');
    const clearLogBtn = document.getElementById('clearLog');
    const toggleSettingsBtn = document.getElementById('toggleSettings');
    const settingsContent = document.getElementById('settingsContent');
    const timeRangeSelect = document.getElementById('timeRange');
    
    // Status elements
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const vehicleCount = document.getElementById('vehicleCount');
    const sessionTotal = document.getElementById('sessionTotal');
    const currentVehicles = document.getElementById('currentVehicles');
    const totalVehicles = document.getElementById('totalVehicles');
    const peakVehicles = document.getElementById('peakVehicles');
    const avgPerMinute = document.getElementById('avgPerMinute');
    const vehicleLog = document.getElementById('vehicleLog');
    
    // Settings elements
    const detectionSensitivity = document.getElementById('detectionSensitivity');
    const sensitivityValue = document.getElementById('sensitivityValue');
    const minVehicleSize = document.getElementById('minVehicleSize');
    const minSizeValue = document.getElementById('minSizeValue');
    const countingLinePosition = document.getElementById('countingLinePosition');
    const linePositionValue = document.getElementById('linePositionValue');
    const enableDirectionDetection = document.getElementById('enableDirectionDetection');
    const enableSpeedEstimation = document.getElementById('enableSpeedEstimation');
    const enableAlerts = document.getElementById('enableAlerts');
    
    // Statistics and data
    let vehicleStats = {
        totalCount: 0,
        currentCount: 0,
        peakCount: 0,
        hourlyData: [],
        vehicleLog: [],
        startTime: null
    };
    
    // Initialize the page
    initializePage();
    
    function initializePage() {
        addEventListeners();
        updateSettingsDisplay();
        initializeChart();
        logMessage('Vehicle monitoring system initialized');
    }
    
    function addEventListeners() {
        // Button events
        startBtn.addEventListener('click', startMonitoring);
        stopBtn.addEventListener('click', stopMonitoring);
        resetBtn.addEventListener('click', resetCount);
        exportLogBtn.addEventListener('click', exportLog);
        clearLogBtn.addEventListener('click', clearLog);
        toggleSettingsBtn.addEventListener('click', toggleSettings);
        
        // Settings events
        detectionSensitivity.addEventListener('input', updateSettingsDisplay);
        minVehicleSize.addEventListener('input', updateSettingsDisplay);
        countingLinePosition.addEventListener('input', updateCountingLine);
        timeRangeSelect.addEventListener('change', updateChart);
        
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
        }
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
                    facingMode: 'environment' // Use back camera for traffic monitoring
                }
            });
            
            video.srcObject = stream;
            
            video.addEventListener('loadedmetadata', () => {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                
                isMonitoring = true;
                vehicleStats.startTime = new Date();
                startBtn.disabled = true;
                stopBtn.disabled = false;
                resetBtn.disabled = false;
                
                updateStatus('success', 'Monitoring traffic');
                logMessage('Traffic monitoring started successfully');
                
                // Start vehicle detection
                startVehicleDetection();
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
        logMessage('Traffic monitoring stopped');
    }
    
    function startVehicleDetection() {
        detectionInterval = setInterval(() => {
            if (video.readyState === video.HAVE_ENOUGH_DATA) {
                detectVehicles();
            }
        }, 100); // 10 FPS for better performance
    }
    
    function detectVehicles() {
        const startTime = performance.now();
        
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Simulate vehicle detection (in real implementation, this would use WebRTC or WebSocket)
        const detectedVehicles = simulateVehicleDetection();
        
        const endTime = performance.now();
        const processingTimeMs = Math.round(endTime - startTime);
        
        // Update statistics
        updateVehicleStats(detectedVehicles, processingTimeMs);
        
        // Draw detection results on canvas
        drawVehicleDetection(detectedVehicles);
    }
    
    function simulateVehicleDetection() {
        // This is a simulation - in real implementation, this would be actual vehicle detection
        const numVehicles = Math.floor(Math.random() * 6); // 0-5 vehicles
        const vehicles = [];
        
        for (let i = 0; i < numVehicles; i++) {
            vehicles.push({
                x: Math.random() * (canvas.width - 150),
                y: Math.random() * (canvas.height - 100),
                width: 100 + Math.random() * 80,
                height: 60 + Math.random() * 40,
                confidence: 0.6 + Math.random() * 0.4,
                direction: Math.random() > 0.5 ? 'left' : 'right',
                speed: Math.random() * 60 + 20, // 20-80 km/h
                type: ['car', 'truck', 'motorcycle'][Math.floor(Math.random() * 3)]
            });
        }
        
        return vehicles;
    }
    
    function drawVehicleDetection(vehicles) {
        // Clear previous drawings
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Draw counting line
        const linePosition = (countingLinePosition.value / 100) * canvas.width;
        ctx.strokeStyle = '#f59e0b';
        ctx.lineWidth = 3;
        ctx.setLineDash([10, 5]);
        ctx.beginPath();
        ctx.moveTo(linePosition, 0);
        ctx.lineTo(linePosition, canvas.height);
        ctx.stroke();
        ctx.setLineDash([]);
        
        // Draw vehicle bounding boxes
        vehicles.forEach((vehicle, index) => {
            const color = getVehicleColor(vehicle.type);
            
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.strokeRect(vehicle.x, vehicle.y, vehicle.width, vehicle.height);
            
            // Draw label
            ctx.fillStyle = color;
            ctx.font = '14px Inter, sans-serif';
            const label = `${vehicle.type.toUpperCase()} ${index + 1} (${Math.round(vehicle.confidence * 100)}%)`;
            ctx.fillText(label, vehicle.x, vehicle.y - 10);
            
            // Draw direction arrow
            if (enableDirectionDetection.checked) {
                drawDirectionArrow(vehicle);
            }
        });
    }
    
    function getVehicleColor(type) {
        switch (type) {
            case 'car': return '#10b981';
            case 'truck': return '#f59e0b';
            case 'motorcycle': return '#ef4444';
            default: return '#6366f1';
        }
    }
    
    function drawDirectionArrow(vehicle) {
        const centerX = vehicle.x + vehicle.width / 2;
        const centerY = vehicle.y + vehicle.height / 2;
        const arrowSize = 15;
        
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        
        if (vehicle.direction === 'right') {
            ctx.moveTo(centerX - arrowSize, centerY - arrowSize/2);
            ctx.lineTo(centerX + arrowSize, centerY);
            ctx.lineTo(centerX - arrowSize, centerY + arrowSize/2);
        } else {
            ctx.moveTo(centerX + arrowSize, centerY - arrowSize/2);
            ctx.lineTo(centerX - arrowSize, centerY);
            ctx.lineTo(centerX + arrowSize, centerY + arrowSize/2);
        }
        
        ctx.closePath();
        ctx.fill();
    }
    
    function updateVehicleStats(vehicles, processingTime) {
        const vehicleCount = vehicles.length;
        
        // Update current count
        vehicleStats.currentCount = vehicleCount;
        document.getElementById('vehicleCount').textContent = `Vehicles: ${vehicleCount}`;
        document.getElementById('currentVehicles').textContent = vehicleCount;
        
        // Update total count
        if (vehicleCount > 0) {
            vehicleStats.totalCount += vehicleCount;
            vehicleStats.peakCount = Math.max(vehicleStats.peakCount, vehicleCount);
        }
        
        document.getElementById('sessionTotal').textContent = `Session: ${vehicleStats.totalCount}`;
        document.getElementById('totalVehicles').textContent = vehicleStats.totalCount;
        document.getElementById('peakVehicles').textContent = vehicleStats.peakCount;
        
        // Calculate average per minute
        if (vehicleStats.startTime) {
            const elapsedMinutes = (new Date() - vehicleStats.startTime) / (1000 * 60);
            const avgPerMin = elapsedMinutes > 0 ? Math.round(vehicleStats.totalCount / elapsedMinutes) : 0;
            document.getElementById('avgPerMinute').textContent = avgPerMin;
        }
        
        // Log vehicle detection
        if (vehicleCount > 0) {
            const timestamp = new Date().toLocaleTimeString();
            const logEntry = {
                time: timestamp,
                count: vehicleCount,
                vehicles: vehicles.map(v => ({ type: v.type, confidence: v.confidence }))
            };
            
            vehicleStats.vehicleLog.push(logEntry);
            addLogEntry(logEntry);
            
            // Update hourly data for chart
            updateHourlyData(vehicleCount);
        }
    }
    
    function addLogEntry(entry) {
        const logElement = document.createElement('div');
        logElement.className = 'log-entry';
        
        const vehicleTypes = entry.vehicles.map(v => v.type).join(', ');
        logElement.innerHTML = `
            <span class="log-time">${entry.time}</span>
            <span class="log-details">${entry.count} vehicles detected: ${vehicleTypes}</span>
        `;
        
        vehicleLog.insertBefore(logElement, vehicleLog.firstChild);
        
        // Keep only last 100 entries
        while (vehicleLog.children.length > 100) {
            vehicleLog.removeChild(vehicleLog.lastChild);
        }
    }
    
    function updateHourlyData(vehicleCount) {
        const now = new Date();
        const hour = now.getHours();
        
        // Find or create hourly data entry
        let hourlyEntry = vehicleStats.hourlyData.find(entry => entry.hour === hour);
        if (!hourlyEntry) {
            hourlyEntry = { hour, count: 0, timestamp: now };
            vehicleStats.hourlyData.push(hourlyEntry);
        }
        
        hourlyEntry.count += vehicleCount;
        hourlyEntry.timestamp = now;
        
        // Keep only last 24 hours
        vehicleStats.hourlyData = vehicleStats.hourlyData.filter(entry => 
            (now - entry.timestamp) < 24 * 60 * 60 * 1000
        );
        
        // Update chart
        updateChart();
    }
    
    function resetCount() {
        vehicleStats = {
            totalCount: 0,
            currentCount: 0,
            peakCount: 0,
            hourlyData: [],
            vehicleLog: [],
            startTime: new Date()
        };
        
        document.getElementById('currentVehicles').textContent = '0';
        document.getElementById('totalVehicles').textContent = '0';
        document.getElementById('peakVehicles').textContent = '0';
        document.getElementById('avgPerMinute').textContent = '0';
        document.getElementById('vehicleCount').textContent = 'Vehicles: 0';
        document.getElementById('sessionTotal').textContent = 'Session: 0';
        
        // Clear log
        vehicleLog.innerHTML = '<div class="log-entry"><span class="log-time">Count reset</span></div>';
        
        // Reset chart
        updateChart();
        
        logMessage('Vehicle count reset');
        showNotification('Vehicle count reset successfully!', 'success');
    }
    
    function exportLog() {
        if (vehicleStats.vehicleLog.length === 0) {
            showNotification('No data to export', 'warning');
            return;
        }
        
        const csvContent = [
            'Time,Vehicle Count,Vehicle Types',
            ...vehicleStats.vehicleLog.map(entry => 
                `${entry.time},${entry.count},"${entry.vehicles.map(v => v.type).join(', ')}"`
            )
        ].join('\n');
        
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `vehicle-log-${new Date().toISOString().slice(0, 10)}.csv`;
        link.click();
        
        logMessage('Vehicle log exported');
        showNotification('Vehicle log exported successfully!', 'success');
    }
    
    function clearLog() {
        vehicleStats.vehicleLog = [];
        vehicleLog.innerHTML = '<div class="log-entry"><span class="log-time">Log cleared</span></div>';
        
        logMessage('Vehicle log cleared');
        showNotification('Vehicle log cleared successfully!', 'success');
    }
    
    function toggleSettings() {
        const isActive = settingsContent.classList.contains('active');
        settingsContent.classList.toggle('active');
        
        const icon = toggleSettingsBtn.querySelector('i');
        icon.className = isActive ? 'fas fa-chevron-down' : 'fas fa-chevron-up';
    }
    
    function updateSettingsDisplay() {
        sensitivityValue.textContent = detectionSensitivity.value;
        minSizeValue.textContent = minVehicleSize.value + 'px';
    }
    
    function updateCountingLine() {
        linePositionValue.textContent = countingLinePosition.value + '%';
        // The counting line position is updated in the drawVehicleDetection function
    }
    
    function initializeChart() {
        const ctx = document.getElementById('trafficChart').getContext('2d');
        trafficChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Vehicles per Hour',
                    data: [],
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#cbd5e1'
                        }
                    }
                },
                scales: {
                    x: {
                        ticks: {
                            color: '#64748b'
                        },
                        grid: {
                            color: '#334155'
                        }
                    },
                    y: {
                        ticks: {
                            color: '#64748b'
                        },
                        grid: {
                            color: '#334155'
                        }
                    }
                }
            }
        });
    }
    
    function updateChart() {
        if (!trafficChart) return;
        
        const timeRange = timeRangeSelect.value;
        let filteredData = [...vehicleStats.hourlyData];
        
        // Filter data based on time range
        const now = new Date();
        switch (timeRange) {
            case '1h':
                filteredData = filteredData.filter(entry => (now - entry.timestamp) < 60 * 60 * 1000);
                break;
            case '6h':
                filteredData = filteredData.filter(entry => (now - entry.timestamp) < 6 * 60 * 60 * 1000);
                break;
            case '24h':
                filteredData = filteredData.filter(entry => (now - entry.timestamp) < 24 * 60 * 60 * 1000);
                break;
            case '7d':
                filteredData = filteredData.filter(entry => (now - entry.timestamp) < 7 * 24 * 60 * 60 * 1000);
                break;
        }
        
        // Sort by hour
        filteredData.sort((a, b) => a.hour - b.hour);
        
        // Update chart data
        trafficChart.data.labels = filteredData.map(entry => `${entry.hour}:00`);
        trafficChart.data.datasets[0].data = filteredData.map(entry => entry.count);
        
        trafficChart.update();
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
    `;
    document.head.appendChild(style);
    
    // Cleanup on page unload
    window.addEventListener('beforeunload', () => {
        if (isMonitoring) {
            stopMonitoring();
        }
    });
});
