// Face Recognition Page JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize variables
    let video = document.getElementById('videoFeed');
    let canvas = document.getElementById('canvas');
    let ctx = canvas.getContext('2d');
    let stream = null;
    let isDetecting = false;
    let detectionInterval = null;
    
    // UI Elements
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const captureBtn = document.getElementById('captureBtn');
    const clearResultsBtn = document.getElementById('clearResults');
    const toggleSettingsBtn = document.getElementById('toggleSettings');
    const settingsContent = document.getElementById('settingsContent');
    
    // Status elements
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const faceCount = document.getElementById('faceCount');
    const sessionTotal = document.getElementById('sessionTotal');
    const currentFaces = document.getElementById('currentFaces');
    const sessionFaces = document.getElementById('sessionFaces');
    const processingTime = document.getElementById('processingTime');
    const detectionLog = document.getElementById('detectionLog');
    
    // Settings elements
    const confidenceSlider = document.getElementById('confidenceSlider');
    const confidenceValue = document.getElementById('confidenceValue');
    const minFaceSizeSlider = document.getElementById('minFaceSize');
    const minFaceSizeValue = document.getElementById('minFaceSizeValue');
    const enableTracking = document.getElementById('enableTracking');
    const enableAlerts = document.getElementById('enableAlerts');
    
    // Statistics
    let sessionStats = {
        totalFaces: 0,
        maxFacesInFrame: 0,
        processingTimes: []
    };
    
    // Initialize the page
    initializePage();
    
    function initializePage() {
        addEventListeners();
        updateSettingsDisplay();
        logMessage('Face recognition system initialized');
    }
    
    function addEventListeners() {
        // Button events
        startBtn.addEventListener('click', startDetection);
        stopBtn.addEventListener('click', stopDetection);
        captureBtn.addEventListener('click', captureFrame);
        clearResultsBtn.addEventListener('click', clearResults);
        toggleSettingsBtn.addEventListener('click', toggleSettings);
        
        // Settings events
        confidenceSlider.addEventListener('input', updateSettingsDisplay);
        minFaceSizeSlider.addEventListener('input', updateSettingsDisplay);
        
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
                    facingMode: 'user'
                }
            });
            
            video.srcObject = stream;
            
            video.addEventListener('loadedmetadata', () => {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                
                isDetecting = true;
                startBtn.disabled = true;
                stopBtn.disabled = false;
                captureBtn.disabled = false;
                
                updateStatus('success', 'Detecting faces');
                logMessage('Camera started successfully');
                
                // Start face detection
                startFaceDetection();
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
        logMessage('Detection stopped');
    }
    
    function startFaceDetection() {
        detectionInterval = setInterval(() => {
            if (video.readyState === video.HAVE_ENOUGH_DATA) {
                detectFaces();
            }
        }, 100); // 10 FPS for better performance
    }
    
    function detectFaces() {
        const startTime = performance.now();
        
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Simulate face detection (in real implementation, this would use WebRTC or WebSocket)
        const detectedFaces = simulateFaceDetection();
        
        const endTime = performance.now();
        const processingTimeMs = Math.round(endTime - startTime);
        
        // Update statistics
        sessionStats.processingTimes.push(processingTimeMs);
        if (sessionStats.processingTimes.length > 100) {
            sessionStats.processingTimes.shift();
        }
        
        // Update UI
        updateDetectionResults(detectedFaces, processingTimeMs);
        
        // Draw detection results on canvas
        drawDetectionResults(detectedFaces);
    }
    
    function simulateFaceDetection() {
        // This is a simulation - in real implementation, this would be actual face detection
        const numFaces = Math.floor(Math.random() * 4); // 0-3 faces
        const faces = [];
        
        for (let i = 0; i < numFaces; i++) {
            faces.push({
                x: Math.random() * (canvas.width - 100),
                y: Math.random() * (canvas.height - 100),
                width: 80 + Math.random() * 40,
                height: 80 + Math.random() * 40,
                confidence: 0.7 + Math.random() * 0.3
            });
        }
        
        return faces;
    }
    
    function drawDetectionResults(faces) {
        // Clear previous drawings
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        // Draw face bounding boxes
        faces.forEach((face, index) => {
            ctx.strokeStyle = '#10b981';
            ctx.lineWidth = 3;
            ctx.strokeRect(face.x, face.y, face.width, face.height);
            
            // Draw label
            ctx.fillStyle = '#10b981';
            ctx.font = '16px Inter, sans-serif';
            ctx.fillText(`Face ${index + 1} (${Math.round(face.confidence * 100)}%)`, 
                        face.x, face.y - 10);
        });
    }
    
    function updateDetectionResults(faces, processingTimeMs) {
        const faceCount = faces.length;
        
        // Update counters
        document.getElementById('faceCount').textContent = `Faces: ${faceCount}`;
        document.getElementById('currentFaces').textContent = faceCount;
        
        // Update session statistics
        if (faceCount > 0) {
            sessionStats.totalFaces = Math.max(sessionStats.totalFaces, faceCount);
            sessionStats.maxFacesInFrame = Math.max(sessionStats.maxFacesInFrame, faceCount);
        }
        
        document.getElementById('sessionTotal').textContent = `Session: ${sessionStats.totalFaces}`;
        document.getElementById('sessionFaces').textContent = sessionStats.totalFaces;
        
        // Update processing time
        const avgProcessingTime = sessionStats.processingTimes.length > 0 
            ? Math.round(sessionStats.processingTimes.reduce((a, b) => a + b, 0) / sessionStats.processingTimes.length)
            : 0;
        document.getElementById('processingTime').textContent = `${avgProcessingTime}ms`;
        
        // Log detection if faces found
        if (faceCount > 0) {
            logMessage(`Detected ${faceCount} face(s) in ${processingTimeMs}ms`);
        }
    }
    
    function captureFrame() {
        if (!isDetecting) return;
        
        // Create download link for captured frame
        const link = document.createElement('a');
        link.download = `face-detection-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.png`;
        link.href = canvas.toDataURL();
        link.click();
        
        logMessage('Frame captured and saved');
        showNotification('Frame captured successfully!', 'success');
    }
    
    function clearResults() {
        sessionStats = {
            totalFaces: 0,
            maxFacesInFrame: 0,
            processingTimes: []
        };
        
        document.getElementById('currentFaces').textContent = '0';
        document.getElementById('sessionFaces').textContent = '0';
        document.getElementById('processingTime').textContent = '0ms';
        document.getElementById('faceCount').textContent = 'Faces: 0';
        document.getElementById('sessionTotal').textContent = 'Session: 0';
        
        // Clear detection log
        detectionLog.innerHTML = '<div class="log-entry"><span class="log-time">Results cleared</span></div>';
        
        logMessage('Results cleared');
        showNotification('Results cleared successfully!', 'success');
    }
    
    function toggleSettings() {
        const isActive = settingsContent.classList.contains('active');
        settingsContent.classList.toggle('active');
        
        const icon = toggleSettingsBtn.querySelector('i');
        icon.className = isActive ? 'fas fa-chevron-down' : 'fas fa-chevron-up';
    }
    
    function updateSettingsDisplay() {
        confidenceValue.textContent = confidenceSlider.value;
        minFaceSizeValue.textContent = minFaceSizeSlider.value + 'px';
    }
    
    function updateStatus(type, message) {
        statusDot.className = `status-dot ${type}`;
        statusText.textContent = message;
    }
    
    function logMessage(message) {
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.innerHTML = `<span class="log-time">${new Date().toLocaleTimeString()}: ${message}</span>`;
        
        detectionLog.insertBefore(logEntry, detectionLog.firstChild);
        
        // Keep only last 50 entries
        while (detectionLog.children.length > 50) {
            detectionLog.removeChild(detectionLog.lastChild);
        }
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
