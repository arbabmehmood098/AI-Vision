import cv2
from ultralytics import YOLO

# Load YOLO model
model = YOLO('best.pt')

# Update class names mapping
model.model.names = {
    0: 'gun',    # was '0'
    1: 'Knife',  # unchanged
    2: 'gun',    # was 'd'
    3: 'gun',    # unchanged
    4: 'gun'     # was 'rifle'
}

# Open webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Error: Could not open webcam.")
    exit()

print("🚀 Starting real-time detection... Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Run YOLO prediction directly on the frame
    results = model(frame, conf=0.6, iou=0.5, verbose=False)

    # Plot the detection results on the frame
    annotated_frame = results[0].plot()

    # Display the annotated frame
    cv2.imshow("YOLOv8 Real-Time Detection", annotated_frame)

    # Quit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
