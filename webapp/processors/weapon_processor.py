import cv2
import numpy as np
import os
from ultralytics import YOLO


class WeaponProcessor:
    def __init__(self):
        """Initialize Weapon Detection processor using YOLO"""
        self.model = None
        self.confidence_threshold = 0.6
        self.iou_threshold = 0.5

        # Class names mapping (from weapon-detector.py)
        self.class_names = {
            0: 'gun',
            1: 'Knife',
            2: 'gun',
            3: 'gun',
            4: 'gun'
        }

        # Threat level colors
        self.threat_colors = {
            'LOW': (0, 255, 0),     # Green
            'MEDIUM': (0, 165, 255),  # Orange
            'HIGH': (0, 0, 255)     # Red
        }

        self.load_model()

    def load_model(self):
        """Load the weapon detection YOLO model"""
        try:
            # Try to find the model in the weapon-detection directory
            model_path = os.path.join(os.path.dirname(
                __file__), '..', '..', 'weapon-detection', 'best.pt')

            if not os.path.exists(model_path):
                # Alternative path
                model_path = os.path.join(os.path.dirname(__file__), 'best.pt')

            if os.path.exists(model_path):
                self.model = YOLO(model_path)
                # Update class names mapping as in the original code
                self.model.model.names = self.class_names
                print(f"✅ Weapon detection model loaded from: {model_path}")
                print(f"Model classes: {self.class_names}")
            else:
                print(
                    f"❌ Warning: Weapon detection model not found at {model_path}")
                self.model = None
        except Exception as e:
            print(f"❌ Error loading weapon detection model: {e}")
            self.model = None

    def determine_threat_level(self, detections):
        """Determine threat level based on detections"""
        if not detections:
            return 'LOW'

        # Count weapons by type
        weapon_counts = {'gun': 0, 'Knife': 0}
        max_confidence = 0

        for detection in detections:
            weapon_type = detection['weapon_type']
            confidence = detection['confidence']

            weapon_counts[weapon_type] = weapon_counts.get(weapon_type, 0) + 1
            max_confidence = max(max_confidence, confidence)

        # Determine threat level
        total_weapons = sum(weapon_counts.values())

        if total_weapons == 0:
            return 'LOW'
        elif weapon_counts.get('gun', 0) > 0 or total_weapons >= 3:
            return 'HIGH'
        elif total_weapons >= 1 and max_confidence > 0.8:
            return 'HIGH'
        else:
            return 'MEDIUM'

    def process_frame(self, frame):
        """Process a frame for weapon detection"""
        results = {
            'detected_weapons': [],
            'weapon_count': 0,
            'threat_level': 'LOW',
            'gun_count': 0,
            'knife_count': 0
        }

        if self.model is None:
            # Draw error message
            cv2.rectangle(frame, (10, 10), (500, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, "Weapon Detection Model Not Available", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            return frame, results

        try:
            # Run YOLO prediction
            yolo_results = self.model(frame, conf=self.confidence_threshold,
                                      iou=self.iou_threshold, verbose=False)

            detections = []

            # Process YOLO results
            for result in yolo_results:
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confs = result.boxes.conf.cpu().numpy()
                    classes = result.boxes.cls.cpu().numpy().astype(int)

                    for box, conf, cls in zip(boxes, confs, classes):
                        if conf >= self.confidence_threshold:
                            x1, y1, x2, y2 = map(int, box)
                            weapon_type = self.class_names.get(cls, 'unknown')

                            detection = {
                                'weapon_type': weapon_type,
                                'confidence': float(conf),
                                'bbox': [x1, y1, x2, y2]
                            }
                            detections.append(detection)

            # Update results
            results['detected_weapons'] = detections
            results['weapon_count'] = len(detections)

            # Count by type
            for detection in detections:
                weapon_type = detection['weapon_type']
                if weapon_type == 'gun':
                    results['gun_count'] += 1
                elif weapon_type == 'Knife':
                    results['knife_count'] += 1

            # Determine threat level
            results['threat_level'] = self.determine_threat_level(detections)

            # Draw detections on frame
            for detection in detections:
                x1, y1, x2, y2 = detection['bbox']
                weapon_type = detection['weapon_type']
                confidence = detection['confidence']

                # Use red color for weapon detections
                color = (0, 0, 255)

                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)

                # Draw label with weapon type and confidence
                label = f"WARNING: {weapon_type.upper()} ({confidence:.2f})"
                label_size = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]

                # Background for label
                cv2.rectangle(frame, (x1, y1 - label_size[1] - 10),
                              (x1 + label_size[0] + 10, y1), color, cv2.FILLED)

                # Label text
                cv2.putText(frame, label, (x1 + 5, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            # Draw warning border if weapons detected
            if results['weapon_count'] > 0:
                frame_height, frame_width = frame.shape[:2]
                border_thickness = 8 if results['threat_level'] == 'HIGH' else 5
                border_color = self.threat_colors[results['threat_level']]

                cv2.rectangle(frame, (border_thickness, border_thickness),
                              (frame_width - border_thickness,
                               frame_height - border_thickness),
                              border_color, border_thickness)

            # Draw status information
            threat_color = self.threat_colors[results['threat_level']]
            status_text = f"{results['threat_level']} THREAT | Detected: {results['weapon_count']}"

            # Background for status text
            status_size = cv2.getTextSize(
                status_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
            cv2.rectangle(frame, (10, 10), (status_size[0] + 20, status_size[1] + 20),
                          (0, 0, 0), cv2.FILLED)

            # Status text
            cv2.putText(frame, status_text, (15, status_size[1] + 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, threat_color, 2)

            # Draw detailed counts if weapons detected
            if results['weapon_count'] > 0:
                y_offset = status_size[1] + 50

                if results['gun_count'] > 0:
                    gun_text = f"Guns: {results['gun_count']}"
                    cv2.rectangle(frame, (10, y_offset - 5), (150, y_offset + 25),
                                  (0, 0, 0), cv2.FILLED)
                    cv2.putText(frame, gun_text, (15, y_offset + 15),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    y_offset += 35

                if results['knife_count'] > 0:
                    knife_text = f"Knives: {results['knife_count']}"
                    cv2.rectangle(frame, (10, y_offset - 5), (150, y_offset + 25),
                                  (0, 0, 0), cv2.FILLED)
                    cv2.putText(frame, knife_text, (15, y_offset + 15),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            return frame, results

        except Exception as e:
            print(f"Error in weapon detection processing: {e}")
            # Draw error message
            cv2.rectangle(frame, (10, 10), (500, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, f"Processing Error: {str(e)[:40]}", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            return frame, results
