import cv2
import os
import numpy as np


class FaceProcessor:
    def __init__(self):
        self.face_cascade = None
        self.load_face_detector()

    def load_face_detector(self):
        """Load OpenCV's Haar Cascade face detector"""
        try:
            # Load the pre-trained Haar Cascade for face detection
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)

            if self.face_cascade.empty():
                print("Error: Could not load face cascade classifier")
                self.face_cascade = None
            else:
                print("Face detector loaded successfully (OpenCV Haar Cascade)")
        except Exception as e:
            print(f"Error loading face detector: {e}")
            self.face_cascade = None

    def process_frame(self, frame):
        """Process a frame for face detection"""
        results = {
            'detected_faces': [],
            'recognized_count': 0,
            'unknown_count': 0
        }

        if self.face_cascade is None:
            # Return frame with error message
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, "Face Detector Not Available", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            return frame, results

        try:
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces using Haar Cascade
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
                flags=cv2.CASCADE_SCALE_IMAGE
            )

            # Process each detected face
            for (x, y, w, h) in faces:
                # For demo purposes, we'll label faces as "Person" since we don't have recognition
                # In a real implementation, you would add face recognition here
                name = f"Person {len(results['detected_faces']) + 1}"
                confidence = 0.85  # Placeholder confidence

                # Draw rectangle around face
                color = (0, 255, 0)  # Green for detected faces
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

                # Draw label with background
                label = f"{name} ({confidence:.2f})"
                label_size = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
                cv2.rectangle(frame, (x, y - label_size[1] - 10),
                              (x + label_size[0], y), color, cv2.FILLED)
                cv2.putText(frame, label, (x, y - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                # Add to results
                face_info = {
                    'name': name,
                    'confidence': float(confidence),
                    'bbox': [x, y, x + w, y + h]
                }
                results['detected_faces'].append(face_info)
                # For demo, count all as "recognized"
                results['recognized_count'] += 1

            # Add summary text to frame
            total_faces = len(faces)
            summary_text = f"Faces Detected: {total_faces} | Using OpenCV Haar Cascade"
            cv2.rectangle(frame, (10, 10), (600, 50), (0, 0, 0), cv2.FILLED)
            cv2.putText(frame, summary_text, (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            # Add note about recognition
            note_text = "Note: Face detection only (recognition requires additional setup)"
            cv2.rectangle(
                frame, (10, frame.shape[0] - 40), (700, frame.shape[0] - 10), (0, 0, 0), cv2.FILLED)
            cv2.putText(frame, note_text, (15, frame.shape[0] - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

            return frame, results

        except Exception as e:
            print(f"Error in face processing: {e}")
            # Return original frame with error
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, f"Processing Error: {str(e)[:30]}", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            return frame, results
