class SmartEyeApp {
    constructor() {
        this.socket = null;
        this.currentProcessor = null;
        this.currentSource = null;
        this.isProcessing = false;
        
        this.init();
    }
    
    init() {
        this.initSocketIO();
        this.initEventListeners();
        this.updateUI();
    }
    
    initSocketIO() {
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('Connected to server');
            this.updateConnectionStatus(true);
        });
        
        this.socket.on('disconnect', () => {
            console.log('Disconnected from server');
            this.updateConnectionStatus(false);
        });
        
        this.socket.on('connected', (data) => {
            console.log('Server response:', data.status);
        });
        
        this.socket.on('video_frame', (data) => {
            this.updateVideoFrame(data.frame);
            this.updateResults(data.results);
        });
        
        this.socket.on('video_source_set', (data) => {
            if (data.success) {
                this.currentSource = data.source;
                this.updateUI();
                console.log(`Video source set to: ${data.source}`);
            } else {
                alert(data.message || 'Failed to set video source');
            }
            this.hideLoading();
        });
        
        this.socket.on('processor_set', (data) => {
            if (data.success) {
                this.currentProcessor = data.processor;
                this.updateProcessorButtons();
                this.updateUI();
                console.log(`Processor set to: ${data.processor}`);
            } else {
                alert('Failed to set processor');
            }
        });
        
        this.socket.on('crowd_mode_set', (data) => {
            if (data.success) {
                console.log(`Crowd mode set to: ${data.mode}`);
            } else {
                alert(data.error || 'Failed to set crowd mode');
            }
        });
        
        this.socket.on('processing_started', (data) => {
            this.isProcessing = true;
            this.updateUI();
            console.log('Processing started');
        });
        
        this.socket.on('processing_stopped', (data) => {
            this.isProcessing = false;
            this.updateUI();
            this.hideVideoFrame();
            console.log('Processing stopped');
        });
        
        this.socket.on('processing_error', (data) => {
            this.isProcessing = false;
            this.updateUI();
            this.hideVideoFrame();
            alert(`Processing error: ${data.error}`);
            console.log('Processing error:', data.error);
        });
    }
    
    initEventListeners() {
        // Video source controls
        document.getElementById('webcamBtn').addEventListener('click', () => {
            this.setVideoSource('webcam');
        });
        
        document.getElementById('uploadBtn').addEventListener('click', () => {
            document.getElementById('videoUpload').click();
        });
        
        document.getElementById('videoUpload').addEventListener('change', (e) => {
            this.uploadVideo(e.target.files[0]);
        });
        
        // Playback controls
        document.getElementById('startBtn').addEventListener('click', () => {
            this.startProcessing();
        });
        
        document.getElementById('stopBtn').addEventListener('click', () => {
            this.stopProcessing();
        });
        
        // Processing mode buttons
        document.querySelectorAll('.btn-processing').forEach(btn => {
            btn.addEventListener('click', () => {
                const processor = btn.getAttribute('data-processor');
                this.setProcessor(processor);
                
                // Show/hide crowd mode selector for crowd monitoring
                if (processor === 'crowd_monitoring') {
                    document.getElementById('crowdModeSelector').style.display = 'block';
                } else {
                    document.getElementById('crowdModeSelector').style.display = 'none';
                }
            });
        });
        
        // Crowd mode selector
        document.getElementById('crowdMode').addEventListener('change', (e) => {
            const mode = e.target.value;
            this.setCrowdMode(mode);
        });
    }
    
    updateConnectionStatus(connected) {
        const statusDot = document.getElementById('connectionStatus');
        const statusText = document.getElementById('statusText');
        
        if (connected) {
            statusDot.classList.add('connected');
            statusText.textContent = 'Connected';
        } else {
            statusDot.classList.remove('connected');
            statusText.textContent = 'Disconnected';
        }
    }
    
    setVideoSource(source) {
        this.showLoading();
        this.socket.emit('set_video_source', { source_type: source });
    }
    
    async uploadVideo(file) {
        if (!file) return;
        
        this.showLoading();
        
        const formData = new FormData();
        formData.append('video', file);
        
        try {
            const response = await fetch('/upload_video', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.currentSource = 'upload';
                this.updateUI();
                console.log('Video uploaded successfully');
            } else {
                alert(result.error || 'Failed to upload video');
            }
        } catch (error) {
            console.error('Upload error:', error);
            alert('Failed to upload video');
        }
        
        this.hideLoading();
    }
    
    setProcessor(processor) {
        this.socket.emit('set_processor', { processor: processor });
    }
    
    setCrowdMode(mode) {
        this.socket.emit('set_crowd_mode', { mode: mode });
    }
    
    startProcessing() {
        if (!this.currentSource || !this.currentProcessor) {
            alert('Please select a video source and processing mode first');
            return;
        }
        
        this.socket.emit('start_processing');
    }
    
    stopProcessing() {
        this.socket.emit('stop_processing');
    }
    
    updateVideoFrame(frameData) {
        const videoFeed = document.getElementById('videoFeed');
        const placeholder = document.getElementById('videoPlaceholder');
        videoFeed.src = `data:image/jpeg;base64,${frameData}`;
        videoFeed.style.display = 'block';
        placeholder.style.display = 'none';
    }
    
    hideVideoFrame() {
        const videoFeed = document.getElementById('videoFeed');
        const placeholder = document.getElementById('videoPlaceholder');
        
        videoFeed.style.display = 'none';
        placeholder.style.display = 'flex';
    }
    
    updateResults(results) {
        const container = document.getElementById('resultsContainer');
        
        if (!results || Object.keys(results).length === 0) {
            container.innerHTML = `
                <div class="no-results">
                    <i class="fas fa-chart-bar"></i>
                    <p>No results available</p>
                </div>
            `;
            return;
        }
        
        let resultsHTML = '<div class="results-content">';
        
        // Face Recognition Results - Show session data
        if (results.detected_faces !== undefined) {
            resultsHTML += `
                <div class="result-item">
                    <h4><i class="fas fa-user-check"></i> Face Recognition</h4>
                    <p><strong>Current Frame:</strong> ${results.detected_faces.length} faces</p>
                    <p>Recognized: ${results.recognized_count} | Unknown: ${results.unknown_count}</p>
                    <p><strong>Session Total:</strong> ${results.session_count} unique people</p>
            `;
            
            // Show list of all recognized people this session
            if (results.session_people && results.session_people.length > 0) {
                resultsHTML += '<div style="margin-top: 8px;"><strong>Recognized People:</strong><br>';
                results.session_people.forEach(person => {
                    const confidence = results.people_details && results.people_details[person] 
                        ? (results.people_details[person].confidence * 100).toFixed(1) 
                        : 'N/A';
                    resultsHTML += `<span style="display: inline-block; margin: 2px 8px 2px 0; padding: 2px 8px; background: #2c5234; border-radius: 12px; font-size: 0.85em;">👤 ${person} (${confidence}%)</span>`;
                });
                resultsHTML += '</div>';
            }
            
            resultsHTML += '</div>';
        }
        
        // ANPR Results - Show session data
        if (results.detected_plates !== undefined) {
            resultsHTML += `
                <div class="result-item">
                    <h4><i class="fas fa-id-card"></i> Number Plate Recognition</h4>
                    <p><strong>Current Frame:</strong> ${results.plate_count} plates</p>
                    <p><strong>Session Total:</strong> ${results.session_count} unique plates</p>
            `;
            
            // Show list of all detected plates this session
            if (results.session_plates && results.session_plates.length > 0) {
                resultsHTML += '<div style="margin-top: 8px;"><strong>Detected Plates:</strong><br>';
                results.session_plates.forEach(plate => {
                    const confidence = results.plate_details && results.plate_details[plate] 
                        ? (results.plate_details[plate].confidence * 100).toFixed(1) 
                        : 'N/A';
                    resultsHTML += `<span style="display: inline-block; margin: 2px 8px 2px 0; padding: 2px 8px; background: #4a3728; border-radius: 12px; font-size: 0.85em;">🚗 ${plate} (${confidence}%)</span>`;
                });
                resultsHTML += '</div>';
            }
            
            resultsHTML += '</div>';
        }
        
        // Crowd Monitoring Results
        if (results.crowd_count !== undefined) {
            resultsHTML += `
                <div class="result-item">
                    <h4><i class="fas fa-users"></i> Crowd Monitoring</h4>
                    <p>Mode: ${results.mode || 'Unknown'}</p>
                    <p>Estimated Count: ${results.crowd_count}</p>
                    <p>Density Map: ${results.density_available ? 'Available' : 'Not Available'}</p>
                </div>
            `;
        }
        
        // Vehicle Counting Results
        if (results.total_count !== undefined) {
            resultsHTML += `
                <div class="result-item">
                    <h4><i class="fas fa-car"></i> Vehicle Counting</h4>
                    <p>Total Vehicles: ${results.total_count}</p>
            `;
            
            if (results.vehicle_counts) {
                Object.entries(results.vehicle_counts).forEach(([type, count]) => {
                    if (count > 0) {
                        resultsHTML += `<p>${type.charAt(0).toUpperCase() + type.slice(1)}: ${count}</p>`;
                    }
                });
            }
            
            resultsHTML += '</div>';
        }
        
        // Weapon Detection Results
    if (results.threat_level !== undefined) {
        const threatColor = results.threat_level === 'HIGH' ? 'color: #ff4757; font-weight: bold;' : 
                        results.threat_level === 'MEDIUM' ? 'color: #ffa726; font-weight: bold;' : 
                        'color: #2ed573; font-weight: bold;';
        
        resultsHTML += `
            <div class="result-item">
                <h4><i class="fas fa-shield-alt"></i> Weapon Detection</h4>
                <p style="${threatColor}">Threat Level: ${results.threat_level}</p>
                <p><strong>Total Weapons:</strong> ${results.weapon_count || 0}</p>
        `;
        
        // Show individual weapon counts
        if (results.gun_count !== undefined && results.gun_count > 0) {
            resultsHTML += `<p style="color: #ff4757;">🔫 Guns: ${results.gun_count}</p>`;
        }
        
        if (results.knife_count !== undefined && results.knife_count > 0) {
            resultsHTML += `<p style="color: #ff4757;">🔪 Knives: ${results.knife_count}</p>`;
        }
        
        // Show detailed detection list if any weapons detected
        if (results.detected_weapons && results.detected_weapons.length > 0) {
            resultsHTML += '<div style="margin-top: 8px;"><strong>Active Detections:</strong><br>';
            results.detected_weapons.forEach((weapon, index) => {
                const confidence = (weapon.confidence * 100).toFixed(1);
                const weaponIcon = weapon.weapon_type === 'gun' ? '🔫' : '🔪';
                resultsHTML += `<span style="display: inline-block; margin: 2px 8px 2px 0; padding: 2px 8px; background: #8B0000; border-radius: 12px; font-size: 0.85em; color: white;">${weaponIcon} ${weapon.weapon_type.toUpperCase()} (${confidence}%)</span>`;
            });
            resultsHTML += '</div>';
        }
        
        // Show "All Clear" message when no weapons
        if (results.weapon_count === 0) {
            resultsHTML += `<p style="color: #2ed573;">✅ Area Clear - No Weapons Detected</p>`;
        }
        
        resultsHTML += '</div>';
    }

        
        resultsHTML += '</div>';
        container.innerHTML = resultsHTML;
    }
    
    updateProcessorButtons() {
        document.querySelectorAll('.btn-processing').forEach(btn => {
            btn.classList.remove('active');
            if (btn.getAttribute('data-processor') === this.currentProcessor) {
                btn.classList.add('active');
            }
        });
    }
    
    updateUI() {
        // Update current mode and source display
        document.getElementById('currentMode').textContent = this.currentProcessor || 'None';
        document.getElementById('currentSource').textContent = this.currentSource || 'None';
        
        // Update button states
        const startBtn = document.getElementById('startBtn');
        const stopBtn = document.getElementById('stopBtn');
        
        const canStart = this.currentSource && this.currentProcessor && !this.isProcessing;
        const canStop = this.isProcessing;
        
        startBtn.disabled = !canStart;
        stopBtn.disabled = !canStop;
        
        // Update processor buttons
        this.updateProcessorButtons();
    }
    
    showLoading() {
        document.getElementById('loadingOverlay').classList.add('show');
    }
    
    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('show');
    }
}

// Initialize the app when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new SmartEyeApp();
});