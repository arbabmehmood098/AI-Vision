from processors.weapon_processor import WeaponProcessor
from processors.anpr_processor import ANPRProcessor
from processors.vehicle_processor import VehicleProcessor
from processors.crowd_processor import CrowdProcessor
from processors.face_processor import FaceProcessor
from flask import Flask, render_template, request, Response, jsonify, redirect, url_for
from flask_socketio import SocketIO, emit
import cv2
import base64
import numpy as np
import threading
import time
import os
import sys
import json
from werkzeug.utils import secure_filename
import eventlet

# Add the parent directories to path for imports
sys.path.append(os.path.join(os.path.dirname(
    __file__), '..', 'face-dataset-generator'))
sys.path.append(os.path.join(os.path.dirname(
    __file__), '..', 'crowd-monitoring'))
sys.path.append(os.path.join(os.path.dirname(
    __file__), '..', 'vehicle-monitoring'))


app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart_eye_secret_key'
app.config['UPLOAD_FOLDER'] = 'uploads'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


class VideoProcessor:
    def __init__(self):
        self.cap = None
        self.current_processor = None
        self.processing_active = False
        self.video_source = None  # 'webcam' or 'upload'
        self.uploaded_video_path = None

        # Initialize processors
        self.processors = {
            'face_recognition': FaceProcessor(),
            'crowd_monitoring': CrowdProcessor(),
            'vehicle_counting': VehicleProcessor(),
            'anpr': ANPRProcessor(),
            'weapon_detection': WeaponProcessor()
        }

    def set_video_source(self, source_type, video_path=None):
        """Set video source to webcam or uploaded video"""
        if self.cap:
            self.cap.release()

        self.video_source = source_type

        if source_type == 'webcam':
            self.cap = cv2.VideoCapture(0)
        elif source_type == 'upload' and video_path:
            self.uploaded_video_path = video_path
            self.cap = cv2.VideoCapture(video_path)
        else:
            return False

        return self.cap.isOpened()

    def set_processor(self, processor_name):
        """Set the current processing mode"""
        if processor_name in self.processors:
            self.current_processor = self.processors[processor_name]
            return True
        return False

    def start_processing(self):
        """Start video processing"""
        # Reset session storage for processors that support it
        if hasattr(self.current_processor, 'reset_session'):
            self.current_processor.reset_session()
            print(
                f"Session storage reset for {type(self.current_processor).__name__}")

        # Reinitialize video capture if it was released
        if self.cap is None or not self.cap.isOpened():
            if self.video_source == 'webcam':
                self.cap = cv2.VideoCapture(0)
            elif self.video_source == 'upload' and self.uploaded_video_path:
                self.cap = cv2.VideoCapture(self.uploaded_video_path)

        self.processing_active = True
        # Use Flask-SocketIO's background task for eventlet compatibility
        socketio.start_background_task(self._process_video)

    def stop_processing(self):
        """Stop video processing"""
        self.processing_active = False
        if self.cap:
            self.cap.release()

    def _process_video(self):
        """Main video processing loop"""
        while self.processing_active and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                if self.video_source == 'upload':
                    # Restart video for uploaded files
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    break
            # Process frame if processor is set
            if self.current_processor:
                processed_frame, results = self.current_processor.process_frame(
                    frame)
                # Convert frame to base64 for streaming
                _, buffer = cv2.imencode('.jpg', processed_frame)
                frame_data = base64.b64encode(buffer).decode('utf-8')
                # Emit frame and results to frontend
                socketio.emit('video_frame', {
                    'frame': frame_data,
                    'results': results
                })
                # Yield to eventlet event loop for proper async delivery
                socketio.sleep(0)
            time.sleep(0.033)  # ~30 FPS

        # If we exit the loop and processing is still active, there was an error
        if self.processing_active:
            self.processing_active = False
            socketio.emit('processing_error', {
                          'error': 'Video capture failed'})


# Global video processor instance
video_processor = VideoProcessor()


@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/face-recognition')
def face_recognition():
    return render_template('face_recognition.html')

@app.route('/vehicle-monitoring')
def vehicle_monitoring():
    return render_template('vehicle_monitoring.html')

@app.route('/crowd-monitoring')
def crowd_monitoring():
    return render_template('crowd_monitoring.html')

@app.route('/anpr')
def anpr():
    return render_template('anpr.html')

@app.route('/weapon-detection')
def weapon_detection():
    return render_template('weapon_detection.html')

@app.route('/live-dashboard')
def live_dashboard():
    return render_template('live_dashboard.html')


@app.route('/upload_video', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400

    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Set video source to uploaded file
        if video_processor.set_video_source('upload', filepath):
            return jsonify({'success': 'Video uploaded successfully', 'filename': filename})
        else:
            return jsonify({'error': 'Failed to load video file'}), 400


@socketio.on('set_video_source')
def handle_set_video_source(data):
    source_type = data.get('source_type')

    if source_type == 'webcam':
        success = video_processor.set_video_source('webcam')
        emit('video_source_set', {'success': success, 'source': 'webcam'})
    elif source_type == 'upload':
        # Video should be uploaded first via /upload_video endpoint
        emit('video_source_set', {'success': False,
             'message': 'Please upload a video first'})


@socketio.on('set_processor')
def handle_set_processor(data):
    processor_name = data.get('processor')
    success = video_processor.set_processor(processor_name)
    emit('processor_set', {'success': success, 'processor': processor_name})


@socketio.on('set_crowd_mode')
def handle_set_crowd_mode(data):
    mode = data.get('mode')
    if mode in ['low_density', 'high_density']:
        crowd_processor = video_processor.processors.get('crowd_monitoring')
        if crowd_processor:
            success = crowd_processor.set_mode(mode)
            emit('crowd_mode_set', {'success': success, 'mode': mode})
        else:
            emit('crowd_mode_set', {'success': False,
                 'error': 'Crowd processor not available'})
    else:
        emit('crowd_mode_set', {'success': False, 'error': 'Invalid mode'})


@socketio.on('start_processing')
def handle_start_processing():
    video_processor.start_processing()
    emit('processing_started', {'status': 'started'})


@socketio.on('stop_processing')
def handle_stop_processing():
    video_processor.stop_processing()
    emit('processing_stopped', {'status': 'stopped'})


@socketio.on('connect')
def handle_connect():
    emit('connected', {'status': 'Connected to Smart Eye server'})


@socketio.on('disconnect')
def handle_disconnect():
    video_processor.stop_processing()


if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
