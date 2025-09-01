// Weapon Detection Page JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize variables
    let video = document.getElementById('videoFeed');
    let canvas = document.getElementById('canvas');
    let ctx = canvas.getContext('2d');
    let stream = null;
    let isDetecting = false;
    let detectionInterval = null;
    let alertSound = null;
    
    // UI Elements
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const emergencyBtn = document.getElementById('emergencyBtn');
    const clearAlertsBtn = document.getElementById('clearAlerts');
    const testAlertBtn = document.getElementById('testAlert');
    const reportIncidentBtn = document.getElementById('reportIncident');
    const exportReportBtn = document.getElementById('exportReport');
    const toggleSettingsBtn = document.getElementById('toggleSettings');
    const settingsContent = document.getElementById('settingsContent');
    
    // Status elements
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const threatLevel = document.getElementById('threatLevel');
    const weaponCount = document.getElementById('weaponCount');
    const threatStatus = document.getElementById('threatStatus');
    const currentThreat = document.getElementById('currentThreat');
    const totalAlerts = document.getElementById('totalAlerts');
    const responseTime = document.getElementById('responseTime');
    const detectionRate = document.getElementById('detectionRate');
    const alertLog = document.getElementById('alertLog');
    const alertBorder = document.getElementById('alertBorder');
    const weaponDetails = document.getElementById('weaponDetails');
    
    // Settings elements
    const detectionSensitivity = document.getElementById('detectionSensitivity');
    const sensitivityValue = document.getElementById('sensitivityValue');
    const threatThreshold = document.getElementById('threatThreshold');
    const thresholdValue = document.getElementById('thresholdValue');
    const minWeaponSize = document.getElementById('minWeaponSize');
    const minSizeValue = document.getElementById('minSizeValue');
    const enableAudioAlerts = document.getElementById('enableAudioAlerts');
    const enableVisualAlerts = document.getElementById('enableVisualAlerts');
    const enableAutoReport = document.getElementById('enableAutoReport');
    
    // Statistics and data
    let weaponStats = {
        totalDetected: 0,
        currentCount: 0,
        totalAlerts: 0,
        responseTimes: [],
        detectedWeapons: [],
        alertHistory: [],
        startTime: null
    };
    
    // Initialize the page
    initializePage();
    
    function initializePage() {
        addEventListeners();
        updateSettingsDisplay();
        initializeAlertSound();
        logMessage('Weapon detection system initialized');
    }
    
    function addEventListeners() {
        // Button events
        startBtn.addEventListener('click', startDetection);
        stopBtn.addEventListener('click', stopDetection);
        emergencyBtn.addEventListener('click', triggerEmergency);
        clearAlertsBtn.addEventListener('click', clearAlerts);
        testAlertBtn.addEventListener('click', testAlert);
        reportIncidentBtn.addEventListener('click', reportIncident);
        exportReportBtn.addEventListener('click', exportReport);
        toggleSettingsBtn.addEventListener('click', toggleSettings);
        
        // Settings events
        detectionSensitivity.addEventListener('input', updateSettingsDisplay);
        threatThreshold.addEventListener('input', updateSettingsDisplay);
        minWeaponSize.addEventListener('input', updateSettingsDisplay);
        
        // Keyboard shortcuts
        document.addEventListener('keydown', handleKeyboard);
    }
    
    function handleKeyboard(e) {
        if (e.code === 'Space' && !isDetecting) {
            e.preventDefault();
            startDetection();
        } else if (e.code === 'Escape' && isDetecting) {
            stopDetection();
        } else if (e.code === 'KeyE') {
            triggerEmergency();
        } else if (e.code === 'KeyT') {
            testAlert();
        }
    }
    
    async function startDetection() {
        try {
            updateStatus('warning', 'Starting camera...');
            logMessage('Requesting camera access...');
            
            // Request camera access
            stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: 'environment' // Use back camera for security monitoring
                }
            });
            
            video.srcObject = stream;
            
            video.addEventListener('loadedmetadata', () => {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                
                isDetecting = true;
                weaponStats.startTime = new Date();
                startBtn.disabled = true;
                stopBtn.disabled = false;
                emergencyBtn.disabled = false;
                
                updateStatus('success', 'Monitoring for weapons');
                logMessage('Weapon detection started successfully');
                
                // Start weapon detection
                startWeaponDetection();
            });
            
        } catch (error) {
            console.error('Error accessing camera:', error);
            updateStatus('error', 'Camera access denied');
            logMessage('Error: ' + error.message);
            showNotification('Camera access denied. Please allow camera permissions.', 'error');
        }
    }
    
    function stopDetection() {
        isDetecting = false;
        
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
        emergencyBtn.disabled = true;
        
        updateStatus('success', 'Ready');
        logMessage('Weapon detection stopped');
    }
    
    function startWeaponDetection() {
        detectionInterval = setInterval(() => {
            if (video.readyState === video.HAVE_ENOUGH_DATA) {
                detectWeapons();
            }
        }, 100); // 10 FPS for better performance
    }
    
    function detectWeapons() {
        const startTime = performance.now();
        
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Simulate weapon detection (in real implementation, this would use WebRTC or WebSocket)
        const detectedWeapons = simulateWeaponDetection();
        
        const endTime = performance.now();
        const processingTimeMs = Math.round(endTime - startTime);
        
        // Update statistics
        weaponStats.responseTimes.push(processingTimeMs);
        if (weaponStats.responseTimes.length > 100) {
            weaponStats.responseTimes.shift();
        }
        
        // Update UI
        updateDetectionResults(detectedWeapons, processingTimeMs);
        
        // Draw detection results on canvas
        drawWeaponDetection(detectedWeapons);
    }
    
    function simulateWeaponDetection() {
        // This is a simulation - in real implementation, this would be actual weapon detection
        const numWeapons = Math.floor(Math.random() * 3); // 0-2 weapons
        const weapons = [];
        
        for (let i = 0; i < numWeapons; i++) {
            const weaponTypes = ['gun', 'knife', 'blade', 'weapon'];
            const weaponType = weaponTypes[Math.floor(Math.random() * weaponTypes.length)];
            const confidence = 0.5 + Math.random() * 0.5;
            
            weapons.push({
                x: Math.random() * (canvas.width - 100),
                y: Math.random() * (canvas.height - 100),
                width: 80 + Math.random() * 40,
                height: 80 + Math.random() * 40,
                type: weaponType,
                confidence: confidence,
                timestamp: new Date(),
                threatLevel: confidence > 0.8 ? 'high' : confidence > 0.6 ? 'medium' : 'low'
            });
        }
        
        return weapons;
    }
    
    function drawWeaponDetection(weapons) {
        // Clear previous drawings
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Draw weapon bounding boxes
        weapons.forEach((weapon, index) => {
            const color = getThreatColor(weapon.threatLevel);
            
            ctx.strokeStyle = color;
            ctx.lineWidth = 3;
            ctx.strokeRect(weapon.x, weapon.y, weapon.width, weapon.height);
            
            // Draw weapon type and confidence
            ctx.fillStyle = color;
            ctx.font = 'bold 16px Inter, sans-serif';
            ctx.fillText(`WEAPON: ${weapon.type.toUpperCase()}`, weapon.x, weapon.y - 10);
            
            ctx.font = '12px Inter, sans-serif';
            ctx.fillText(`${Math.round(weapon.confidence * 100)}%`, weapon.x, weapon.y + weapon.height + 20);
            
            // Draw threat level indicator
            ctx.fillStyle = 'rgba(239, 68, 68, 0.3)';
            ctx.fillRect(weapon.x, weapon.y, weapon.width, weapon.height);
        });
    }
    
    function getThreatColor(level) {
        switch (level) {
            case 'high': return '#ef4444';
            case 'medium': return '#f59e0b';
            case 'low': return '#10b981';
            default: return '#6366f1';
        }
    }
    
    function updateDetectionResults(weapons, processingTime) {
        const weaponCount = weapons.length;
        
        // Update current count
        weaponStats.currentCount = weaponCount;
        document.getElementById('weaponCount').textContent = `Weapons: ${weaponCount}`;
        
        // Update total count
        if (weaponCount > 0) {
            weaponStats.totalDetected += weaponCount;
        }
        
        // Determine overall threat level
        let overallThreat = 'LOW';
        if (weapons.length > 0) {
            const highThreatWeapons = weapons.filter(w => w.threatLevel === 'high');
            const mediumThreatWeapons = weapons.filter(w => w.threatLevel === 'medium');
            
            if (highThreatWeapons.length > 0) {
                overallThreat = 'HIGH';
            } else if (mediumThreatWeapons.length > 0) {
                overallThreat = 'MEDIUM';
            }
        }
        
        // Update threat level display
        updateThreatLevel(overallThreat);
        document.getElementById('threatStatus').textContent = `Threat: ${overallThreat}`;
        document.getElementById('currentThreat').textContent = overallThreat;
        
        // Update response time
        const avgResponseTime = weaponStats.responseTimes.length > 0 ? 
            Math.round(weaponStats.responseTimes.reduce((a, b) => a + b, 0) / weaponStats.responseTimes.length) : 0;
        document.getElementById('responseTime').textContent = `${avgResponseTime}ms`;
        
        // Update detection rate
        const detectionRate = weaponStats.totalDetected > 0 ? 
            Math.round((weaponStats.totalDetected / (weaponStats.totalDetected + Math.random() * 10)) * 100) : 0;
        document.getElementById('detectionRate').textContent = `${detectionRate}%`;
        
        // Handle alerts
        if (weaponCount > 0) {
            handleWeaponAlert(weapons, overallThreat);
        } else {
            // Clear alert border if no weapons detected
            alertBorder.classList.remove('active');
        }
        
        // Add new weapons to list
        weapons.forEach(weapon => {
            if (!weaponStats.detectedWeapons.find(w => w.type === weapon.type && 
                Math.abs(w.timestamp - weapon.timestamp) < 5000)) { // Avoid duplicates within 5 seconds
                weaponStats.detectedWeapons.unshift(weapon);
                addWeaponToList(weapon);
            }
        });
        
        // Keep only last 50 weapons
        if (weaponStats.detectedWeapons.length > 50) {
            weaponStats.detectedWeapons = weaponStats.detectedWeapons.slice(0, 50);
        }
    }
    
    function updateThreatLevel(level) {
        threatLevel.className = `threat-level ${level.toLowerCase()}`;
        threatLevel.querySelector('span').textContent = level;
    }
    
    function handleWeaponAlert(weapons, threatLevel) {
        if (enableVisualAlerts.checked) {
            alertBorder.classList.add('active');
        }
        
        if (enableAudioAlerts.checked && alertSound) {
            alertSound.play().catch(e => console.log('Audio alert failed:', e));
        }
        
        // Create alert entry
        const alertEntry = {
            timestamp: new Date(),
            threatLevel: threatLevel.toLowerCase(),
            weaponCount: weapons.length,
            weapons: weapons.map(w => ({ type: w.type, confidence: w.confidence }))
        };
        
        weaponStats.alertHistory.unshift(alertEntry);
        weaponStats.totalAlerts++;
        
        // Update alert count
        document.getElementById('totalAlerts').textContent = weaponStats.totalAlerts;
        
        // Add alert to log
        addAlertToLog(alertEntry);
        
        // Auto report if enabled
        if (enableAutoReport.checked && threatLevel === 'HIGH') {
            reportIncident();
        }
        
        // Show notification
        const message = `${weapons.length} weapon(s) detected - ${threatLevel} threat level`;
        showNotification(message, threatLevel === 'HIGH' ? 'error' : 'warning');
    }
    
    function addAlertToLog(alert) {
        const alertElement = document.createElement('div');
        alertElement.className = `alert-entry ${alert.threatLevel}`;
        
        const weaponTypes = alert.weapons.map(w => w.type).join(', ');
        
        alertElement.innerHTML = `
            <div class="alert-icon ${alert.threatLevel}">
                <i class="fas fa-${alert.threatLevel === 'high' ? 'exclamation-triangle' : 'shield-alt'}"></i>
            </div>
            <div class="alert-info">
                <div class="alert-time">${alert.timestamp.toLocaleTimeString()}</div>
                <div class="alert-message">${alert.weaponCount} weapon(s) detected: ${weaponTypes}</div>
            </div>
            <div class="alert-level ${alert.threatLevel}">${alert.threatLevel.toUpperCase()}</div>
        `;
        
        // Insert at the beginning
        if (alertLog.querySelector('.no-alerts')) {
            alertLog.innerHTML = '';
        }
        alertLog.insertBefore(alertElement, alertLog.firstChild);
        
        // Keep only last 20 alerts in UI
        while (alertLog.children.length > 20) {
            alertLog.removeChild(alertLog.lastChild);
        }
    }
    
    function addWeaponToList(weapon) {
        const weaponElement = document.createElement('div');
        weaponElement.className = 'weapon-item';
        
        weaponElement.innerHTML = `
            <div class="weapon-icon">
                <i class="fas fa-${weapon.type === 'gun' ? 'crosshairs' : 'cut'}"></i>
            </div>
            <div class="weapon-info">
                <div class="weapon-type">${weapon.type.toUpperCase()}</div>
                <div class="weapon-time">${weapon.timestamp.toLocaleTimeString()}</div>
                <div class="weapon-confidence">Confidence: ${Math.round(weapon.confidence * 100)}%</div>
            </div>
            <div class="weapon-threat ${weapon.threatLevel}">${weapon.threatLevel.toUpperCase()}</div>
        `;
        
        // Insert at the beginning
        if (weaponDetails.querySelector('.no-weapons')) {
            weaponDetails.innerHTML = '';
        }
        weaponDetails.insertBefore(weaponElement, weaponDetails.firstChild);
        
        // Keep only last 20 weapons in UI
        while (weaponDetails.children.length > 20) {
            weaponDetails.removeChild(weaponDetails.lastChild);
        }
        
        // Enable action buttons
        reportIncidentBtn.disabled = false;
        exportReportBtn.disabled = false;
    }
    
    function triggerEmergency() {
        // Simulate emergency response
        showNotification('EMERGENCY ALERT: Security breach detected!', 'error');
        
        // Create emergency alert
        const emergencyAlert = {
            timestamp: new Date(),
            threatLevel: 'high',
            weaponCount: weaponStats.currentCount,
            weapons: weaponStats.detectedWeapons.slice(0, 5).map(w => ({ type: w.type, confidence: w.confidence })),
            emergency: true
        };
        
        weaponStats.alertHistory.unshift(emergencyAlert);
        weaponStats.totalAlerts++;
        
        document.getElementById('totalAlerts').textContent = weaponStats.totalAlerts;
        addAlertToLog(emergencyAlert);
        
        logMessage('Emergency alert triggered');
    }
    
    function testAlert() {
        // Simulate test alert
        const testAlert = {
            timestamp: new Date(),
            threatLevel: 'medium',
            weaponCount: 1,
            weapons: [{ type: 'test', confidence: 0.9 }],
            test: true
        };
        
        weaponStats.alertHistory.unshift(testAlert);
        weaponStats.totalAlerts++;
        
        document.getElementById('totalAlerts').textContent = weaponStats.totalAlerts;
        addAlertToLog(testAlert);
        
        showNotification('Test alert triggered', 'info');
        logMessage('Test alert triggered');
    }
    
    function reportIncident() {
        if (weaponStats.detectedWeapons.length === 0) {
            showNotification('No weapons detected to report', 'warning');
            return;
        }
        
        // Simulate incident report
        const report = {
            timestamp: new Date(),
            weapons: weaponStats.detectedWeapons.slice(0, 10),
            totalAlerts: weaponStats.totalAlerts,
            threatLevel: document.getElementById('currentThreat').textContent
        };
        
        logMessage(`Incident report generated: ${report.weapons.length} weapons, ${report.totalAlerts} alerts`);
        showNotification('Incident report generated successfully', 'success');
    }
    
    function exportReport() {
        if (weaponStats.alertHistory.length === 0) {
            showNotification('No data to export', 'warning');
            return;
        }
        
        const csvContent = [
            'Timestamp,Threat Level,Weapon Count,Weapon Types,Emergency,Test',
            ...weaponStats.alertHistory.map(alert => 
                `${alert.timestamp.toISOString()},${alert.threatLevel},${alert.weaponCount},"${alert.weapons.map(w => w.type).join(', ')}",${alert.emergency || false},${alert.test || false}`
            )
        ].join('\n');
        
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `weapon-detection-report-${new Date().toISOString().slice(0, 10)}.csv`;
        link.click();
        
        logMessage('Weapon detection report exported');
        showNotification('Report exported successfully!', 'success');
    }
    
    function clearAlerts() {
        weaponStats.alertHistory = [];
        weaponStats.totalAlerts = 0;
        document.getElementById('totalAlerts').textContent = '0';
        alertLog.innerHTML = '<div class="no-alerts"><i class="fas fa-shield-alt"></i><p>No alerts detected</p></div>';
        
        logMessage('Alerts cleared');
        showNotification('Alerts cleared successfully!', 'success');
    }
    
    function toggleSettings() {
        const isActive = settingsContent.classList.contains('active');
        settingsContent.classList.toggle('active');
        
        const icon = toggleSettingsBtn.querySelector('i');
        icon.className = isActive ? 'fas fa-chevron-down' : 'fas fa-chevron-up';
    }
    
    function updateSettingsDisplay() {
        sensitivityValue.textContent = detectionSensitivity.value;
        thresholdValue.textContent = threatThreshold.value;
        minSizeValue.textContent = minWeaponSize.value + 'px';
    }
    
    function initializeAlertSound() {
        // Create a simple alert sound using Web Audio API
        try {
            const audioContext = new (window.AudioContext || window.webkitAudioContext)();
            alertSound = {
                play: () => {
                    const oscillator = audioContext.createOscillator();
                    const gainNode = audioContext.createGain();
                    
                    oscillator.connect(gainNode);
                    gainNode.connect(audioContext.destination);
                    
                    oscillator.frequency.setValueAtTime(800, audioContext.currentTime);
                    oscillator.frequency.setValueAtTime(600, audioContext.currentTime + 0.1);
                    
                    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
                    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.3);
                    
                    oscillator.start(audioContext.currentTime);
                    oscillator.stop(audioContext.currentTime + 0.3);
                }
            };
        } catch (e) {
            console.log('Web Audio API not supported');
        }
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
        if (isDetecting) {
            stopDetection();
        }
    });
});
