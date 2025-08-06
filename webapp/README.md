# Smart Eye Web Application

A comprehensive computer vision web platform that integrates multiple AI-powered analysis tools including facial recognition, crowd monitoring, vehicle counting, automatic number plate recognition, and weapon detection.

## Features

### 🎯 Computer Vision Capabilities
- **Facial Recognition**: Detect and recognize faces from a pre-trained database
- **Crowd Monitoring**: Real-time crowd density estimation and counting
- **Vehicle Counting**: Multi-class vehicle detection and counting with tracking
- **Automatic Number Plate Recognition (ANPR)**: License plate detection and text extraction
- **Weapon Detection**: Security-focused weapon and threat detection

### 🖥️ User Interface
- Modern, responsive web interface
- Real-time video streaming with WebSocket communication
- Support for both webcam input and video file upload
- Live results display with detailed analytics
- Intuitive control panel for switching between analysis modes

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Webcam (optional, for live video input)

### Setup Instructions

1. **Clone the repository** (if not already done):
   ```bash
   git clone <repository-url>
   cd Smart-Eye
   ```

2. **Install webapp dependencies**:
   ```bash
   cd webapp
   pip install -r requirements.txt
   ```

3. **Install additional dependencies for existing modules**:
   ```bash
   # Face recognition dependencies
   cd ../face-dataset-generator
   pip install -r requirements.txt
   
   # Crowd monitoring dependencies
   cd ../crowd-monitoring
   pip install -r requirements.txt
   
   # Vehicle monitoring dependencies
   cd ../vehicle-monitoring
   pip install -r requirements.txt
   ```

4. **Prepare face recognition data** (optional):
   - Create a `data` folder in `face-dataset-generator/`
   - Add subfolders for each person you want to recognize
   - Place multiple photos of each person in their respective folders
   - Example structure:
     ```
     face-dataset-generator/
     └── data/
         ├── person1/
         │   ├── photo1.jpg
         │   └── photo2.jpg
         └── person2/
             ├── photo1.jpg
             └── photo2.jpg
     ```

5. **Ensure model files are present**:
   - `crowd-monitoring/partBmodel_best.pth.tar` (crowd counting model)
   - `vehicle-monitoring/vehicle-detection-v3.pt` (vehicle detection model)
   - `face-dataset-generator/yolo11n.pt` or `yolov8n.pt` (face detection model)

## Running the Application

1. **Start the web server**:
   ```bash
   cd webapp
   python app.py
   ```

2. **Access the application**:
   - Open your web browser
   - Navigate to `http://localhost:5000`
   - The Smart Eye interface will load

## Usage Guide

### Getting Started
1. **Select Video Source**:
   - Click "Webcam" to use your camera
   - Click "Upload Video" to analyze a video file

2. **Choose Analysis Mode**:
   - Click one of the five processing buttons:
     - Facial Recognition
     - Crowd Monitoring
     - Vehicle Counting
     - Number Plate Recognition
     - Weapon Detection

3. **Start Processing**:
   - Click the "Start" button to begin analysis
   - View real-time results in the results panel
   - Click "Stop" to end processing

### Features Overview

#### Facial Recognition
- Detects faces in real-time
- Matches against known faces database
- Shows recognition confidence scores
- Counts known vs unknown faces

#### Crowd Monitoring
- Estimates crowd density using CSRNet model
- Provides real-time crowd count
- Visualizes density heatmap overlay
- Suitable for crowd management applications

#### Vehicle Counting
- Detects and tracks multiple vehicle types (cars, bikes, trucks, rickshaws)
- Maintains count using DeepSORT tracking
- Shows individual class counts
- Includes counting zone visualization

#### ANPR (Automatic Number Plate Recognition)
- Detects license plate regions
- Extracts text from plates (placeholder implementation)
- Shows detection confidence
- Suitable for traffic monitoring

#### Weapon Detection
- Monitors for potential weapons or threats
- Shows threat level indicators
- Security-focused analysis (placeholder implementation)
- Real-time alerting system

## Technical Architecture

### Backend (Flask + SocketIO)
- **Flask**: Web framework for HTTP requests and file uploads
- **SocketIO**: Real-time communication for video streaming
- **OpenCV**: Computer vision processing
- **PyTorch**: Deep learning model inference
- **YOLO**: Object detection framework

### Frontend (HTML + CSS + JavaScript)
- **Responsive Design**: Works on desktop and mobile devices
- **Real-time Updates**: WebSocket-based live video and results
- **Modern UI**: Clean, intuitive interface with smooth animations
- **File Upload**: Drag-and-drop video upload support

### Processing Pipeline
1. Video input (webcam or uploaded file)
2. Frame-by-frame processing using selected AI model
3. Real-time results streaming to frontend
4. Live visualization and analytics display

## File Structure

```
webapp/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
├── templates/
│   └── index.html        # Main web interface
├── static/
│   ├── css/
│   │   └── style.css     # Styling and responsive design
│   └── js/
│       └── app.js        # Frontend JavaScript logic
├── processors/           # AI processing modules
│   ├── __init__.py
│   ├── face_processor.py      # Face recognition logic
│   ├── crowd_processor.py     # Crowd monitoring logic
│   ├── vehicle_processor.py   # Vehicle counting logic
│   ├── anpr_processor.py      # License plate recognition
│   └── weapon_processor.py    # Weapon detection
└── uploads/              # Temporary video file storage
```

## Troubleshooting

### Common Issues

1. **Camera not working**:
   - Check camera permissions in browser
   - Ensure no other applications are using the camera
   - Try refreshing the page

2. **Model files missing**:
   - Ensure all .pt and .pth.tar files are in correct locations
   - Check file paths in processor modules

3. **Poor performance**:
   - Close other applications to free up system resources
   - Consider using GPU acceleration if available
   - Reduce video resolution for better performance

4. **Installation errors**:
   - Update pip: `pip install --upgrade pip`
   - Install packages one by one to identify issues
   - Check Python version compatibility

### Performance Optimization

- **GPU Support**: Install CUDA-compatible PyTorch for GPU acceleration
- **Model Optimization**: Use TensorRT or ONNX for faster inference
- **Frame Skipping**: Process every nth frame for real-time performance
- **Resolution Scaling**: Reduce input resolution for faster processing

## Development

### Adding New Features
1. Create new processor in `processors/` directory
2. Import and initialize in `app.py`
3. Add corresponding button in `index.html`
4. Update JavaScript handlers in `app.js`
5. Style new elements in `style.css`

### Extending Functionality
- Add new AI models by creating processor classes
- Implement database storage for results
- Add user authentication and session management
- Create REST API endpoints for external integration

## License

This project is part of the Smart Eye computer vision platform. Please refer to the main project license for usage terms.

## Support

For issues, feature requests, or contributions, please refer to the main Smart Eye project repository.