from ultralytics import YOLO
import cv2

# Load your YOLOv8 model
model = YOLO("vehicle-detection-v2.pt")

# Open a video file
cap = cv2.VideoCapture('input3.mp4')

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Run YOLOv8 inference (real-time)
    results = model.predict(source=frame, conf=0.15,
                            stream=True)

    # Plot and display detections
    for r in results:
        annotated_frame = r.plot(conf=False,
                                 line_width=2,
                                 font_size=0.5)

    cv2.imshow("YOLOv8 Live Detection", annotated_frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
