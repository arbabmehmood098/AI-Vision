// ANPR System Page JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize variables
    let video = document.getElementById('videoFeed');
    let canvas = document.getElementById('canvas');
    let ctx = canvas.getContext('2d');
    let stream = null;
    let isDetecting = false;
    let detectionInterval = null;
    let selectedPlate = null;
    
    // UI Elements
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const captureBtn = document.getElementById('captureBtn');
    const exportResultsBtn = document.getElementById('exportResults');
    const clearResultsBtn = document.getElementById('clearResults');
    const validatePlateBtn = document.getElementById('validatePlate');
    const blacklistPlateBtn = document.getElementById('blacklistPlate');
    const toggleSettingsBtn = document.getElementById('toggleSettings');
    const settingsContent = document.getElementById('settingsContent');
    
    // Status elements
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const plateCount = document.getElementById('plateCount');
    const sessionTotal = document.getElementById('sessionTotal');
    const currentPlates = document.getElementById('currentPlates');
    const totalPlates = document.getElementById('totalPlates');
    const recognitionRate = document.getElementById('recognitionRate');
    const avgProcessing = document.getElementById('avgProcessing');
    const plateList = document.getElementById('plateList');
    const plateDetails = document.getElementById('plateDetails');
    
    // Settings elements
    const detectionSensitivity = document.getElementById('detectionSensitivity');
    const sensitivityValue = document.getElementById('sensitivityValue');
    const minPlateSize = document.getElementById('minPlateSize');
    const minSizeValue = document.getElementById('minSizeValue');
    const ocrConfidence = document.getElementById('ocrConfidence');
    const ocrValue = document.getElementById('ocrValue');
    const enableValidation = document.getElementById('enableValidation');
    const enableBlacklist = document.getElementById('enableBlacklist');
    const enableAlerts = document.getElementById('enableAlerts');
    
    // Statistics and data
    let anprStats = {
        totalDetected: 0,
        currentCount: 0,
        successfulReads: 0,
        processingTimes: [],
        detectedPlates: [],
        blacklistedPlates: ['ABC123', 'XYZ789', 'DEF456'], // Sample blacklist
        startTime: null
    };
    
    // Initialize the page
    initializePage();
    
    function initializePage() {
        addEventListeners();
        updateSettingsDisplay();
        logMessage('ANPR system initialized');
    }
    
    function addEventListeners() {
        // Button events
        startBtn.addEventListener('click', startDetection);
        stopBtn.addEventListener('click', stopDetection);
        captureBtn.addEventListener('click', captureFrame);
        exportResultsBtn.addEventListener('click', exportResults);
        clearResultsBtn.addEventListener('click', clearResults);
        validatePlateBtn.addEventListener('click', validateSelectedPlate);
        blacklistPlateBtn.addEventListener('click', blacklistSelectedPlate);
        toggleSettingsBtn.addEventListener('click', toggleSettings);
        
        // Settings events
        detectionSensitivity.addEventListener('input', updateSettingsDisplay);
        minPlateSize.addEventListener('input', updateSettingsDisplay);
        ocrConfidence.addEventListener('input', updateSettingsDisplay);
        
        // Keyboard shortcuts
        document.addEventListener('keydown', handleKeyboard);
    }
    
    function handleKeyboard(e) {
        if (e.code === 'Space' && !isDetecting) {
            e.preventDefault();
            startDetection();
        } else if (e.code === 'Escape' && isDetecting) {
            stopDetection();
        } else if (e.code === 'KeyC' && isDetecting) {
            captureFrame();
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
                    facingMode: 'environment' // Use back camera for ANPR
                }
            });
            
            video.srcObject = stream;
            
            video.addEventListener('loadedmetadata', () => {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                
                isDetecting = true;
                anprStats.startTime = new Date();
                startBtn.disabled = true;
                stopBtn.disabled = false;
                captureBtn.disabled = false;
                
                updateStatus('success', 'Detecting plates');
                logMessage('ANPR detection started successfully');
                
                // Start plate detection
                startPlateDetection();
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
        captureBtn.disabled = true;
        
        updateStatus('success', 'Ready');
        logMessage('ANPR detection stopped');
    }
    
    function startPlateDetection() {
        detectionInterval = setInterval(() => {
            if (video.readyState === video.HAVE_ENOUGH_DATA) {
                detectPlates();
            }
        }, 100); // 10 FPS for better performance
    }
    
    function detectPlates() {
        const startTime = performance.now();
        
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Simulate plate detection (in real implementation, this would use WebRTC or WebSocket)
        const detectedPlates = simulatePlateDetection();
        
        const endTime = performance.now();
        const processingTimeMs = Math.round(endTime - startTime);
        
        // Update statistics
        anprStats.processingTimes.push(processingTimeMs);
        if (anprStats.processingTimes.length > 100) {
            anprStats.processingTimes.shift();
        }
        
        // Update UI
        updateDetectionResults(detectedPlates, processingTimeMs);
        
        // Draw detection results on canvas
        drawPlateDetection(detectedPlates);
    }
    
    function simulatePlateDetection() {
        // This is a simulation - in real implementation, this would be actual plate detection
        const numPlates = Math.floor(Math.random() * 3); // 0-2 plates
        const plates = [];
        
        for (let i = 0; i < numPlates; i++) {
            const plateNumber = generateRandomPlateNumber();
            const confidence = 0.6 + Math.random() * 0.4;
            
            plates.push({
                x: Math.random() * (canvas.width - 200),
                y: Math.random() * (canvas.height - 80),
                width: 150 + Math.random() * 100,
                height: 60 + Math.random() * 20,
                number: plateNumber,
                confidence: confidence,
                timestamp: new Date(),
                isValid: Math.random() > 0.2, // 80% valid
                isBlacklisted: anprStats.blacklistedPlates.includes(plateNumber)
            });
        }
        
        return plates;
    }
    
    function generateRandomPlateNumber() {
        const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
        const numbers = '0123456789';
        
        let plate = '';
        // Generate 3 letters
        for (let i = 0; i < 3; i++) {
            plate += letters.charAt(Math.floor(Math.random() * letters.length));
        }
        // Generate 3 numbers
        for (let i = 0; i < 3; i++) {
            plate += numbers.charAt(Math.floor(Math.random() * numbers.length));
        }
        
        return plate;
    }
    
    function drawPlateDetection(plates) {
        // Clear previous drawings
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Draw plate bounding boxes
        plates.forEach((plate, index) => {
            let color = '#10b981'; // Green for valid
            if (plate.isBlacklisted) {
                color = '#ef4444'; // Red for blacklisted
            } else if (!plate.isValid) {
                color = '#f59e0b'; // Orange for invalid
            }
            
            ctx.strokeStyle = color;
            ctx.lineWidth = 3;
            ctx.strokeRect(plate.x, plate.y, plate.width, plate.height);
            
            // Draw plate number
            ctx.fillStyle = color;
            ctx.font = 'bold 16px Inter, sans-serif';
            ctx.fillText(plate.number, plate.x, plate.y - 10);
            
            // Draw confidence
            ctx.font = '12px Inter, sans-serif';
            ctx.fillText(`${Math.round(plate.confidence * 100)}%`, plate.x, plate.y + plate.height + 20);
        });
    }
    
    function updateDetectionResults(plates, processingTime) {
        const plateCount = plates.length;
        
        // Update current count
        anprStats.currentCount = plateCount;
        document.getElementById('plateCount').textContent = `Plates: ${plateCount}`;
        document.getElementById('currentPlates').textContent = plateCount;
        
        // Update total count
        if (plateCount > 0) {
            anprStats.totalDetected += plateCount;
            anprStats.successfulReads += plates.filter(p => p.isValid).length;
        }
        
        document.getElementById('sessionTotal').textContent = `Session: ${anprStats.totalDetected}`;
        document.getElementById('totalPlates').textContent = anprStats.totalDetected;
        
        // Update recognition rate
        const rate = anprStats.totalDetected > 0 ? 
            Math.round((anprStats.successfulReads / anprStats.totalDetected) * 100) : 0;
        document.getElementById('recognitionRate').textContent = `${rate}%`;
        
        // Update average processing time
        const avgTime = anprStats.processingTimes.length > 0 ? 
            Math.round(anprStats.processingTimes.reduce((a, b) => a + b, 0) / anprStats.processingTimes.length) : 0;
        document.getElementById('avgProcessing').textContent = `${avgTime}ms`;
        
        // Add new plates to list
        plates.forEach(plate => {
            if (!anprStats.detectedPlates.find(p => p.number === plate.number && 
                Math.abs(p.timestamp - plate.timestamp) < 5000)) { // Avoid duplicates within 5 seconds
                anprStats.detectedPlates.unshift(plate);
                addPlateToList(plate);
                
                // Check for alerts
                if (enableAlerts.checked) {
                    if (plate.isBlacklisted) {
                        showNotification(`Blacklisted plate detected: ${plate.number}`, 'error');
                    } else if (!plate.isValid) {
                        showNotification(`Invalid plate format: ${plate.number}`, 'warning');
                    }
                }
            }
        });
        
        // Keep only last 50 plates
        if (anprStats.detectedPlates.length > 50) {
            anprStats.detectedPlates = anprStats.detectedPlates.slice(0, 50);
        }
    }
    
    function addPlateToList(plate) {
        const plateElement = document.createElement('div');
        plateElement.className = 'plate-item';
        plateElement.dataset.plateNumber = plate.number;
        
        let statusClass = 'valid';
        let statusText = 'Valid';
        
        if (plate.isBlacklisted) {
            statusClass = 'blacklisted';
            statusText = 'Blacklisted';
        } else if (!plate.isValid) {
            statusClass = 'invalid';
            statusText = 'Invalid';
        }
        
        plateElement.innerHTML = `
            <div class="plate-number">${plate.number}</div>
            <div class="plate-info">
                <div class="plate-time">${plate.timestamp.toLocaleTimeString()}</div>
                <div class="plate-confidence">Confidence: ${Math.round(plate.confidence * 100)}%</div>
            </div>
            <div class="plate-status ${statusClass}">${statusText}</div>
        `;
        
        // Add click event
        plateElement.addEventListener('click', () => selectPlate(plate));
        
        // Insert at the beginning
        if (plateList.querySelector('.no-plates')) {
            plateList.innerHTML = '';
        }
        plateList.insertBefore(plateElement, plateList.firstChild);
        
        // Keep only last 20 items in UI
        while (plateList.children.length > 20) {
            plateList.removeChild(plateList.lastChild);
        }
    }
    
    function selectPlate(plate) {
        // Remove previous selection
        document.querySelectorAll('.plate-item').forEach(item => {
            item.classList.remove('selected');
        });
        
        // Add selection to clicked item
        const plateElement = document.querySelector(`[data-plate-number="${plate.number}"]`);
        if (plateElement) {
            plateElement.classList.add('selected');
        }
        
        selectedPlate = plate;
        showPlateDetails(plate);
        
        // Enable action buttons
        validatePlateBtn.disabled = false;
        blacklistPlateBtn.disabled = false;
    }
    
    function showPlateDetails(plate) {
        const detailsHTML = `
            <div class="plate-details">
                <div class="detail-group">
                    <div class="detail-label">Plate Number</div>
                    <div class="detail-value plate-number">${plate.number}</div>
                </div>
                <div class="detail-group">
                    <div class="detail-label">Detection Time</div>
                    <div class="detail-value">${plate.timestamp.toLocaleString()}</div>
                </div>
                <div class="detail-group">
                    <div class="detail-label">Confidence</div>
                    <div class="detail-value">${Math.round(plate.confidence * 100)}%</div>
                </div>
                <div class="detail-group">
                    <div class="detail-label">Status</div>
                    <div class="detail-value">${plate.isBlacklisted ? 'Blacklisted' : plate.isValid ? 'Valid' : 'Invalid'}</div>
                </div>
                <div class="detail-group">
                    <div class="detail-label">Location</div>
                    <div class="detail-value">${plate.x}, ${plate.y}</div>
                </div>
                <div class="detail-group">
                    <div class="detail-label">Size</div>
                    <div class="detail-value">${plate.width} × ${plate.height}px</div>
                </div>
            </div>
        `;
        
        plateDetails.innerHTML = detailsHTML;
    }
    
    function captureFrame() {
        if (!isDetecting) return;
        
        // Create download link for captured frame
        const link = document.createElement('a');
        link.download = `anpr-capture-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.png`;
        link.href = canvas.toDataURL();
        link.click();
        
        logMessage('Frame captured and saved');
        showNotification('Frame captured successfully!', 'success');
    }
    
    function validateSelectedPlate() {
        if (!selectedPlate) return;
        
        // Simulate validation
        const isValid = Math.random() > 0.3; // 70% chance of being valid
        selectedPlate.isValid = isValid;
        
        // Update the plate in the list
        const plateElement = document.querySelector(`[data-plate-number="${selectedPlate.number}"]`);
        if (plateElement) {
            const statusElement = plateElement.querySelector('.plate-status');
            statusElement.textContent = isValid ? 'Valid' : 'Invalid';
            statusElement.className = `plate-status ${isValid ? 'valid' : 'invalid'}`;
        }
        
        // Update details
        showPlateDetails(selectedPlate);
        
        logMessage(`Plate ${selectedPlate.number} validation: ${isValid ? 'Valid' : 'Invalid'}`);
        showNotification(`Plate validation: ${isValid ? 'Valid' : 'Invalid'}`, isValid ? 'success' : 'warning');
    }
    
    function blacklistSelectedPlate() {
        if (!selectedPlate) return;
        
        if (selectedPlate.isBlacklisted) {
            // Remove from blacklist
            anprStats.blacklistedPlates = anprStats.blacklistedPlates.filter(p => p !== selectedPlate.number);
            selectedPlate.isBlacklisted = false;
            
            // Update the plate in the list
            const plateElement = document.querySelector(`[data-plate-number="${selectedPlate.number}"]`);
            if (plateElement) {
                const statusElement = plateElement.querySelector('.plate-status');
                statusElement.textContent = 'Valid';
                statusElement.className = 'plate-status valid';
            }
            
            logMessage(`Plate ${selectedPlate.number} removed from blacklist`);
            showNotification('Plate removed from blacklist', 'success');
        } else {
            // Add to blacklist
            anprStats.blacklistedPlates.push(selectedPlate.number);
            selectedPlate.isBlacklisted = true;
            
            // Update the plate in the list
            const plateElement = document.querySelector(`[data-plate-number="${selectedPlate.number}"]`);
            if (plateElement) {
                const statusElement = plateElement.querySelector('.plate-status');
                statusElement.textContent = 'Blacklisted';
                statusElement.className = 'plate-status blacklisted';
            }
            
            logMessage(`Plate ${selectedPlate.number} added to blacklist`);
            showNotification('Plate added to blacklist', 'warning');
        }
        
        // Update details
        showPlateDetails(selectedPlate);
    }
    
    function exportResults() {
        if (anprStats.detectedPlates.length === 0) {
            showNotification('No data to export', 'warning');
            return;
        }
        
        const csvContent = [
            'Plate Number,Detection Time,Confidence,Status,Valid,Blacklisted',
            ...anprStats.detectedPlates.map(plate => 
                `${plate.number},${plate.timestamp.toISOString()},${plate.confidence},${plate.isBlacklisted ? 'Blacklisted' : plate.isValid ? 'Valid' : 'Invalid'},${plate.isValid},${plate.isBlacklisted}`
            )
        ].join('\n');
        
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `anpr-results-${new Date().toISOString().slice(0, 10)}.csv`;
        link.click();
        
        logMessage('ANPR results exported');
        showNotification('ANPR results exported successfully!', 'success');
    }
    
    function clearResults() {
        anprStats.detectedPlates = [];
        plateList.innerHTML = '<div class="no-plates"><i class="fas fa-id-card"></i><p>No plates detected yet</p></div>';
        plateDetails.innerHTML = '<div class="no-selection"><i class="fas fa-mouse-pointer"></i><p>Select a plate from the list to view details</p></div>';
        
        selectedPlate = null;
        validatePlateBtn.disabled = true;
        blacklistPlateBtn.disabled = true;
        
        logMessage('ANPR results cleared');
        showNotification('ANPR results cleared successfully!', 'success');
    }
    
    function toggleSettings() {
        const isActive = settingsContent.classList.contains('active');
        settingsContent.classList.toggle('active');
        
        const icon = toggleSettingsBtn.querySelector('i');
        icon.className = isActive ? 'fas fa-chevron-down' : 'fas fa-chevron-up';
    }
    
    function updateSettingsDisplay() {
        sensitivityValue.textContent = detectionSensitivity.value;
        minSizeValue.textContent = minPlateSize.value + 'px';
        ocrValue.textContent = ocrConfidence.value;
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
