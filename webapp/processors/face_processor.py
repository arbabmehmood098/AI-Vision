import cv2
import numpy as np
import os

class FaceProcessor:
    def __init__(self):
        # Initialize with basic face detection using OpenCV
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Session storage for detected faces
        self.detected_faces_session = set()
        self.face_count_session = 0

    def reset_session(self):
        """Reset the session storage - called when processing starts"""
        self.detected_faces_session.clear()
        self.face_count_session = 0
        print("Face detection session storage reset")

    def process_frame(self, frame):
        results = {
            'detected_faces': [],
            'face_count': 0,
            'session_total': len(self.detected_faces_session),
            'processing_time': 0
        }

        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces using OpenCV Haar Cascade
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5, 
            minSize=(30, 30)
        )

        face_count = 0
        for (x, y, w, h) in faces:
            face_count += 1
            
            # Draw bounding box
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, f"Face {face_count}", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            # Add face info to results
            face_info = {
                'id': face_count,
                'bbox': [x, y, x+w, y+h],
                'confidence': 0.8  # Default confidence for OpenCV detection
            }
            results['detected_faces'].append(face_info)

        results['face_count'] = face_count
        
        # Update session count
        if face_count > 0:
            self.face_count_session = max(self.face_count_session, face_count)
            self.detected_faces_session.add(f"Frame_{len(self.detected_faces_session)}")

        return frame, results

    def get_session_stats(self):
        """Get current session statistics"""
        return {
            'total_faces_detected': len(self.detected_faces_session),
            'max_faces_in_frame': self.face_count_session
        }
