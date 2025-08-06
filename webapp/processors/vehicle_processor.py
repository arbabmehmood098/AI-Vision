import cv2
import numpy as np
from collections import defaultdict
import os
import sys

# Add vehicle-monitoring to path
vehicle_dir = os.path.join(os.path.dirname(
    __file__), '..', '..', 'vehicle-monitoring')
sys.path.append(vehicle_dir)

try:
    from ultralytics import YOLO
    from deep_sort_realtime.deepsort_tracker import DeepSort
except ImportError:
    print("Warning: YOLO or DeepSort not available. Vehicle counting may not work properly.")
    YOLO = None
    DeepSort = None


class VehicleProcessor:
    def __init__(self):
        self.model = None
        self.tracker = None
        self.counted_ids = set()
        self.vehicle_counts = defaultdict(int)
        self.total_count = 0
        self.vehicle_classifications = {}

        # Configuration
        self.valid_classes = ['bike', 'car', 'htv', 'rickshaw']
        self.class_colors = {
            'bike': (0, 255, 0),      # Green
            'car': (255, 0, 0),       # Blue
            'htv': (0, 0, 255),       # Red
            'rickshaw': (255, 255, 0)  # Cyan
        }
        self.confidence_threshold = 0.15
        self.correction_confidence_threshold = 0.15
        self.max_age = 30

        # Dynamic counting box (will be set based on frame size)
        self.counting_box = None

        self.load_model()

    def load_model(self):
        """Load the vehicle detection model"""
        if YOLO is None or DeepSort is None:
            print("YOLO or DeepSort not available")
            return

        try:
            model_path = os.path.join(os.path.dirname(
                __file__), '..', '..', 'vehicle-monitoring', 'vehicle-detection-v3.pt')
            if not os.path.exists(model_path):
                print(f"Warning: Model file not found at {model_path}")
                return

            self.model = YOLO(model_path)
            self.tracker = DeepSort(max_age=self.max_age)
            print("Vehicle detection model loaded successfully")
        except Exception as e:
            print(f"Error loading vehicle detection model: {e}")
            self.model = None
            self.tracker = None

    def set_counting_box(self, frame_width, frame_height):
        """Set counting box based on frame dimensions"""
        if self.counting_box is None:
            # Set counting box to bottom center area of frame
            box_width = frame_width // 3
            box_height = frame_height // 4
            x1 = frame_width // 3
            y1 = frame_height - box_height - 50
            x2 = x1 + box_width
            y2 = y1 + box_height
            self.counting_box = [x1, y1, x2, y2]

    def process_frame(self, frame):
        """Process a frame for vehicle detection and counting"""
        results = {
            'total_count': self.total_count,
            'vehicle_counts': dict(self.vehicle_counts),
            'detected_vehicles': []
        }

        if self.model is None or self.tracker is None:
            # Return frame with error message
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, "Vehicle Model Not Available", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            return frame, results

        try:
            frame_height, frame_width = frame.shape[:2]
            self.set_counting_box(frame_width, frame_height)

            # Run YOLO detection
            detection_results = self.model(frame, verbose=False)[0]

            detections = []
            for box in detection_results.boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = self.model.names[cls]

                if class_name in self.valid_classes and conf > self.confidence_threshold:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    detections.append(
                        ([x1, y1, x2 - x1, y2 - y1], conf, class_name))

            # Update tracker
            tracks = self.tracker.update_tracks(detections, frame=frame)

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
                    det_cx, det_cy = (
                        det_x1 + det_x2) // 2, (det_y1 + det_y2) // 2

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
                box_x1, box_y1, box_x2, box_y2 = self.counting_box
                in_counting_box = (box_x1 <= cx <= box_x2) and (
                    box_y1 <= cy <= box_y2)

                # Count vehicle if it's in the box and hasn't been counted before
                if in_counting_box and track_id not in self.counted_ids:
                    self.counted_ids.add(track_id)
                    self.vehicle_counts[vehicle_class] += 1
                    self.total_count += 1
                    self.vehicle_classifications[track_id] = (
                        vehicle_class, confidence, distance_from_bottom)
                    print(
                        f"Counted {vehicle_class} (ID: {track_id}) - Total: {self.total_count}")

                # Correction logic
                elif track_id in self.counted_ids and track_id in self.vehicle_classifications:
                    old_class, old_confidence, old_distance = self.vehicle_classifications[
                        track_id]

                    if (distance_from_bottom < old_distance and confidence > old_confidence and
                            vehicle_class != old_class and confidence > self.correction_confidence_threshold):

                        # Correct the counts
                        self.vehicle_counts[old_class] -= 1
                        self.vehicle_counts[vehicle_class] += 1
                        self.vehicle_classifications[track_id] = (
                            vehicle_class, confidence, distance_from_bottom)

                        print(
                            f"Corrected {track_id}: {old_class} -> {vehicle_class}")

                # Draw bounding box with class-specific color
                color = self.class_colors.get(vehicle_class, (255, 255, 255))
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                # Draw label
                label = f"{vehicle_class} ID:{track_id}"
                cv2.putText(frame, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

                # Add to results
                vehicle_info = {
                    'class': vehicle_class,
                    'track_id': track_id,
                    'confidence': confidence,
                    'bbox': [x1, y1, x2, y2],
                    'counted': track_id in self.counted_ids
                }
                results['detected_vehicles'].append(vehicle_info)

            # Draw counting box
            box_x1, box_y1, box_x2, box_y2 = self.counting_box
            cv2.rectangle(frame, (box_x1, box_y1),
                          (box_x2, box_y2), (0, 0, 255), 2)
            cv2.putText(frame, "COUNTING ZONE", (box_x1, box_y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            # Draw count information
            y_offset = 30
            # Total count
            cv2.rectangle(frame, (5, 5), (250, 40), (0, 0, 0), -1)
            cv2.putText(frame, f"TOTAL: {self.total_count}", (10, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            # Individual class counters
            y_offset += 50
            for vehicle_type in self.valid_classes:
                count = self.vehicle_counts.get(vehicle_type, 0)
                cv2.rectangle(frame, (5, y_offset - 25),
                              (200, y_offset + 5), (0, 0, 0), -1)
                color = self.class_colors.get(vehicle_type, (255, 255, 255))
                cv2.putText(frame, f"{vehicle_type.upper()}: {count}", (10, y_offset),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                y_offset += 30

            # Update results
            results['total_count'] = self.total_count
            results['vehicle_counts'] = dict(self.vehicle_counts)

            return frame, results

        except Exception as e:
            print(f"Error in vehicle processing: {e}")
            # Return original frame with error
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, f"Processing Error: {str(e)[:30]}", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            return frame, results
