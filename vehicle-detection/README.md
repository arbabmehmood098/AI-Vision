# Smart Vehicle Counter

A sophisticated vehicle counting system that uses YOLO object detection and DeepSORT tracking to count vehicles in a designated counting zone. Features intelligent classification correction and high-quality video output.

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

1. **Choose a sample input video** (provided):
   - `input1.mp4` (large sample)
   - `input2.mp4` (smaller sample)

2. **Configure the counting zone** in `config.py`:
   ```python
   VIDEO_PATH = "input1.mp4"  # or "input2.mp4"
   COUNTING_BOX = [200, 300, 800, 500]  # [x1, y1, x2, y2]
   ```

3. **Run the vehicle counter**:
   ```bash
   python vehicle-counter.py
   ```

4. **Controls**:
   - Press `q` to quit
   - Output video saves as `output1.mp4` or `output2.mp4` (edit code to change output name)

## ⚙️ Configuration

### **Video Settings**
```python
VIDEO_PATH = "input1.mp4"  # or "input2.mp4"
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
- `output1.mp4` and `output2.mp4` are sample outputs generated from the provided input videos
- Each output contains all overlays and counters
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
├── input1.mp4                # Sample input video 1
├── input2.mp4                # Sample input video 2
├── output1.mp4               # Sample output video 1
├── output2.mp4               # Sample output video 2
└── results/                  # Model evaluation results and images
```

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is part of the Smart-Eye system for intelligent vehicle monitoring. 