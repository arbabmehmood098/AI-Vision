# 🚗 Vehicle Detection Module – Smart Eye (Safe City Project)

This module is part of the **Smart Eye** initiative — a safe city solution focused on real-time surveillance and analysis. The **Vehicle Detection** module performs object detection on video feeds to identify various vehicle types using custom-trained YOLOv8 models.

---

## 📦 Features

- 🔍 **Live Inference on Sample Videos**  
  Use our demo script to test live detection on sample CCTV footage.

- 🎯 **Model Switching Support**  
  Choose between two YOLOv8 models depending on your use case:
  - `vehicle-detection-v1.pt`: Trained on a **CCTV-specific dataset** (~4–5k images)
  - `vehicle-detection-v2.pt`: Trained on a **larger, generic dataset** (~10k images)

- 🧠 **Custom YOLOv8 Training**  
  Models are trained using the [Ultralytics YOLO](https://docs.ultralytics.com/) framework for high accuracy and real-time performance.

---

## 📁 Directory Structure

\`\`\`
vehicle-detection/
├── live-demo.py
├── vehicle-detection-v1.pt
├── vehicle-detection-v2.pt 
|── input1.mp4
│── input2.mp4
│── input3.mp4
└── README.md
\`\`\`

---

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip install ultralytics opencv-python
```

### 2. Run Demo
```bash
python live-demo.py
```

- You can choose the model to run by modifying the 'model = YOLO("vehicle-detection-v1.pt")' line to v2
- You can choose the video to run by modifying the 'cap = cv2.VideoCapture('input3.mp4')' line to input1/input2/input3

---

## 🧪 Model Details

| Model | Dataset Size | Type | Notes                                                                                 |
|-------|--------------|------|---------------------------------------------------------------------------------------|
| \`vehicle-detection-v1.pt\` | 4–5k images | CCTV-focused            | Best for security camera feeds                |
| \`vehicle-detection-v2.pt\` | 10k images  | General vehicle dataset | Broader vehicle types but less tuned for CCTV |

---

## 🎯 Use Case

This module is designed for:
- 🏙️ Urban surveillance
- 🚦 Traffic analysis
- 🛡️ Law enforcement systems

As part of the **Smart Eye** system, it integrates seamlessly into broader analytics pipelines for safe city management.

---

## 📌 Future Improvements
- Vehicle counting 
- Multi-camera tracking
