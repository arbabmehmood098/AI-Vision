from ultralytics import YOLO
import cv2

# Load your YOLOv8 model
model = YOLO("vehicle-detection-v1.pt")

# Open a video file or webcam stream (0 = default webcam)
cap = cv2.VideoCapture('input1.mp4')  # Replace 0 with 'video.mp4' for a file

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Run YOLOv8 inference (real-time)
    results = model.predict(source=frame, conf=0.3,
                            stream=True)

    # Plot and display detections
    for r in results:
        annotated_frame = r.plot()

    cv2.imshow("YOLOv8 Live Detection", annotated_frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
