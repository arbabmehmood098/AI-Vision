# Smart Vehicle Counter

A sophisticated vehicle counting system that uses YOLO object detection and DeepSORT tracking to count vehicles in a designated counting zone. Features intelligent classification correction and high-quality video output.

---

## 🏷️ Model Training & Dataset

This model was trained on the [Vehicle Detection v2 dataset](https://app.roboflow.com/fahads-workspace-mtddw/vehicle-detection-v2-tk3i7/1) and further fine-tuned on the [Vehicle Detection v5 dataset](https://app.roboflow.com/fahads-workspace-mtddw/vehicle-detection-v5-yi3vk/1), both prepared and hosted on Roboflow.

- **Base training:** [Vehicle Detection v2](https://app.roboflow.com/fahads-workspace-mtddw/vehicle-detection-v2-tk3i7/1)
- **Fine-tuning:** [Vehicle Detection v5](https://app.roboflow.com/fahads-workspace-mtddw/vehicle-detection-v5-yi3vk/1)

---

## 🚗 Features

### **Multi-class Vehicle Detection**
- Detects 4 vehicle types: **bike**, **car**, **htv**, **rickshaw**
- Color-coded bounding boxes for easy identification:
  - 🟢 **Bike**: Green
  - 🔵 **Car**: Blue  
  - 🔴 **HTV**: Red
  - 🟡 **Rickshaw**: Cyan

### **Smart Counting System**
- **Box-based counting zone**: Vehicles are counted when their center enters a configurable rectangular zone
- **Duplicate prevention**: Each vehicle is counted only once using unique track IDs
- **Real-time counters**: Live display of total count and individual class counts

### **Intelligent Classification Correction**
- **Automatic correction**: Updates vehicle classification as vehicles get closer to camera
- **Confidence-based**: Only corrects when model confidence is high
- **Distance-aware**: Prioritizes corrections when vehicles are closer (better visibility)
- **Configurable threshold**: Adjust correction sensitivity via config

### **Video Output**
- **High-quality output**: Saves processed video with all overlays and counters
- **MP4 format**: Compatible with most video players
- **Same resolution**: Maintains display quality

### **User-Friendly Interface**
- **Resizable window**: Automatically scales to fit your screen
- **Visual feedback**: Clear counting zone and live counters
- **Easy configuration**: All settings in one config file

## 📋 Requirements

```bash
pip install -r requirements.txt
```

**Required packages:**
- `opencv-python`
- `deep_sort_realtime`
- `ultralytics`
- `numpy`

## �� Quick Start

1. **Set your input video path** in `config.py`:
   ```python
   VIDEO_PATH = "your_input_video.mp4"
   COUNTING_BOX = [200, 300, 800, 500]  # [x1, y1, x2, y2]
   ```

2. **Run the vehicle counter**:
   ```bash
   python vehicle-counter.py
   ```

3. **Controls**:
   - Press `q` to quit
   - Output video saves as specified in your configuration (edit code to change output name)

## ⚙️ Configuration

### **Video Settings**
```python
VIDEO_PATH = "your_input_video.mp4"
MODEL_PATH = "vehicle-detection-v3.pt"  # YOLO model
```

### **Counting Zone**
```python
COUNTING_BOX = [200, 300, 800, 500]  # [x1, y1, x2, y2]
# Adjust these coordinates to match your video layout
```

### **Detection Settings**
```python
CONFIDENCE_THRESHOLD = 0.15  # Minimum confidence for detection
CORRECTION_CONFIDENCE_THRESHOLD = 0.7  # Confidence required for correction
```

### **Display Settings**
```python
MAX_DISPLAY_WIDTH = 1280   # Maximum window width
MAX_DISPLAY_HEIGHT = 720   # Maximum window height
SHOW_TRACK_IDS = True      # Show vehicle IDs
```

## 🔧 How It Works

### **1. Vehicle Detection & Tracking**
- YOLO model detects vehicles in each frame
- DeepSORT assigns unique IDs and tracks vehicles across frames
- Each vehicle maintains its ID while visible

### **2. Box-Based Counting**
- Vehicles are counted when their center enters the counting zone
- Simple and reliable - no complex line crossing logic
- Easy to adjust for any video layout

### **3. Classification Correction**
- Monitors vehicle distance and classification confidence
- Automatically corrects misclassifications when:
  - Vehicle gets closer to camera
  - Model confidence increases
  - Classification changes to different class
  - New confidence exceeds threshold

### **4. Output Generation**
- Processes video in real-time
- Saves output with all visual elements
- Maintains original video quality

## 📊 Output

### **Real-time Display**
- Live video with colored bounding boxes
- Counting zone highlighted in red
- Real-time counters for total and each class

### **Console Output**
```
Counted car (ID: 1) - Total: 1
Corrected 1: car -> htv (confidence: 0.85)
Updated counts - car: 0, htv: 1
```

### **Video Output**
- Output video contains all overlays and counters
- Same resolution as display
- MP4 format for compatibility

### **Final Summary**
```
=== Final Vehicle Count ===
Total vehicles counted: 15
car: 8
bike: 3
htv: 3
rickshaw: 1
```

## 🎯 Use Cases

- **Traffic monitoring** at intersections
- **Vehicle counting** for traffic analysis
- **Parking lot** vehicle tracking
- **Highway** traffic flow analysis
- **Research** and data collection

## 🔧 Troubleshooting

### **Adjusting Counting Zone**
If vehicles aren't being counted:
1. Check if counting box is visible in the video
2. Adjust `COUNTING_BOX` coordinates in `config.py`
3. Ensure box covers the area where vehicles should be counted

### **Classification Issues**
If classifications are incorrect:
- **Increase correction threshold**: Set `CORRECTION_CONFIDENCE_THRESHOLD` higher (e.g., 0.8)
- **Decrease for more corrections**: Set lower (e.g., 0.6)

### **Performance Issues**
- **Reduce video resolution** if processing is slow
- **Increase confidence threshold** to filter weak detections
- **Adjust display size** in config

### **Video Output Issues**
- Ensure sufficient disk space
- Check if output file is being overwritten
- Verify MP4 codec support on your system

## 📁 Project Structure

```
vehicle-detection/
├── vehicle-counter.py         # Main application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── vehicle-detection-v3.pt   # YOLO model
└── results/                  # Model evaluation results and images
```

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is part of the Smart-Eye project for intelligent safe city systems