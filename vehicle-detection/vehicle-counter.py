import cv2
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
import numpy as np
from collections import defaultdict
from config import *

# Load YOLO model
model = YOLO(MODEL_PATH)

# Load video
cap = cv2.VideoCapture(VIDEO_PATH)

# Get video properties
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Calculate display size (resize to fit screen)
if frame_width > MAX_DISPLAY_WIDTH or frame_height > MAX_DISPLAY_HEIGHT:
    # Calculate scaling factor
    scale_x = MAX_DISPLAY_WIDTH / frame_width
    scale_y = MAX_DISPLAY_HEIGHT / frame_height
    scale = min(scale_x, scale_y)

    display_width = int(frame_width * scale)
    display_height = int(frame_height * scale)
else:
    display_width = frame_width
    display_height = frame_height

# Initialize VideoWriter to save output
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('output.mp4', fourcc, cap.get(
    cv2.CAP_PROP_FPS), (display_width, display_height))

# Scale counting box coordinates for display
scaled_counting_box = [
    int(COUNTING_BOX[0] * display_width / frame_width),  # x1
    int(COUNTING_BOX[1] * display_height / frame_height),  # y1
    int(COUNTING_BOX[2] * display_width / frame_width),  # x2
    int(COUNTING_BOX[3] * display_height / frame_height)   # y2
]

# DeepSORT tracker
tracker = DeepSort(max_age=MAX_AGE)

# Counted IDs and vehicle counts
counted_ids = set()
vehicle_counts = defaultdict(int)
total_count = 0

# Track vehicle classifications for correction
# track_id -> (class, confidence, distance_from_bottom)
vehicle_classifications = {}

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Resize frame for display
    if frame_width != display_width or frame_height != display_height:
        frame = cv2.resize(frame, (display_width, display_height))

    results = model(frame, verbose=False)[0]

    detections = []
    for box in results.boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        class_name = model.names[cls]

        if class_name in VALID_CLASSES and conf > CONFIDENCE_THRESHOLD:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            detections.append(
                ([x1, y1, x2 - x1, y2 - y1], conf, class_name))

    tracks = tracker.update_tracks(detections, frame=frame)

    for track in tracks:
        if not track.is_confirmed():
            continue

        track_id = track.track_id
        ltrb = track.to_ltrb()
        x1, y1, x2, y2 = map(int, ltrb)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        # Get vehicle class from track
        vehicle_class = None
        confidence = 0
        for detection in detections:
            det_x1, det_y1, det_w, det_h = detection[0]
            det_x2, det_y2 = det_x1 + det_w, det_y1 + det_h
            det_cx, det_cy = (det_x1 + det_x2) // 2, (det_y1 + det_y2) // 2

            # Check if this detection corresponds to current track
            if abs(cx - det_cx) < 50 and abs(cy - det_cy) < 50:
                vehicle_class = detection[2]
                confidence = detection[1]
                break

        if vehicle_class is None:
            continue

        # Calculate distance from bottom (closer = better classification)
        distance_from_bottom = frame.shape[0] - y2

        # Check if vehicle center is inside the counting box
        box_x1, box_y1, box_x2, box_y2 = scaled_counting_box
        in_counting_box = (box_x1 <= cx <= box_x2) and (box_y1 <= cy <= box_y2)

        # Count vehicle if it's in the box and hasn't been counted before
        if in_counting_box and track_id not in counted_ids:
            counted_ids.add(track_id)
            vehicle_counts[vehicle_class] += 1
            total_count += 1
            vehicle_classifications[track_id] = (
                vehicle_class, confidence, distance_from_bottom)
            print(
                f"Counted {vehicle_class} (ID: {track_id}) - Total: {total_count}")

        # Correction logic: Update classification if vehicle is closer and confidence is higher
        elif track_id in counted_ids and track_id in vehicle_classifications:
            old_class, old_confidence, old_distance = vehicle_classifications[track_id]

            # Check if new classification is better (closer to camera and higher confidence)
            if (distance_from_bottom < old_distance and confidence > old_confidence and
                    vehicle_class != old_class and confidence > CORRECTION_CONFIDENCE_THRESHOLD):

                # Correct the counts
                vehicle_counts[old_class] -= 1
                vehicle_counts[vehicle_class] += 1
                vehicle_classifications[track_id] = (
                    vehicle_class, confidence, distance_from_bottom)

                print(
                    f"Corrected {track_id}: {old_class} -> {vehicle_class} (confidence: {confidence:.2f})")
                print(
                    f"Updated counts - {old_class}: {vehicle_counts[old_class]}, {vehicle_class}: {vehicle_counts[vehicle_class]}")

        # Draw bounding box with class-specific color
        color = CLASS_COLORS.get(vehicle_class, (255, 255, 255))
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        # Draw label with class name and ID
        if SHOW_TRACK_IDS:
            label = f"{vehicle_class} ID:{track_id}"
        else:
            label = vehicle_class
        cv2.putText(frame, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # Draw counting box
    box_x1, box_y1, box_x2, box_y2 = scaled_counting_box
    cv2.rectangle(frame, (box_x1, box_y1), (box_x2, box_y2), (0, 0, 255), 2)
    cv2.putText(frame, "COUNTING ZONE", (box_x1, box_y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    # Draw count information with better visibility
    y_offset = 30
    # Background rectangle for total count
    cv2.rectangle(frame, (5, 5), (250, 40), (0, 0, 0), -1)
    cv2.putText(frame, f"TOTAL: {total_count}", (10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # Individual class counters - always show all classes
    y_offset += 50
    for vehicle_type in VALID_CLASSES:
        count = vehicle_counts.get(vehicle_type, 0)
        # Background rectangle for each counter
        cv2.rectangle(frame, (5, y_offset - 25),
                      (200, y_offset + 5), (0, 0, 0), -1)
        color = CLASS_COLORS.get(vehicle_type, (255, 255, 255))
        cv2.putText(frame, f"{vehicle_type.upper()}: {count}", (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        y_offset += 30

    # Write the frame to output video
    out.write(frame)

    # Create window with proper size
    cv2.namedWindow("Vehicle Counter", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Vehicle Counter", display_width, display_height)

    cv2.imshow("Vehicle Counter", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()

# Print final results
print("\n=== Final Vehicle Count ===")
print(f"Total vehicles counted: {total_count}")
for vehicle_type, count in vehicle_counts.items():
    print(f"{vehicle_type}: {count}")
