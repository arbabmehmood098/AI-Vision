import cv2
import numpy as np
import os

class ANPRProcessor:
    def __init__(self):
        # Initialize with basic text detection using OpenCV
        self.plate_count_session = 0
        self.total_plates_detected = 0

    def reset_session(self):
        """Reset the session storage"""
        self.plate_count_session = 0
        self.total_plates_detected = 0
        print("ANPR session storage reset")

    def process_frame(self, frame):
        """Process a frame for license plate detection"""
        results = {
            'plate_count': 0,
            'session_total': self.total_plates_detected,
            'detected_plates': []
        }

        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        plate_count = 0
        for contour in contours:
            # Filter contours by area and aspect ratio (typical for license plates)
            area = cv2.contourArea(contour)
            if 1000 < area < 50000:  # Adjust these values based on your camera setup
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / float(h)
                
                # License plates typically have aspect ratio between 2.0 and 5.0
                if 2.0 < aspect_ratio < 5.0:
                    plate_count += 1
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(frame, f"Plate {plate_count}", (x, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                    
                    # Add plate info to results
                    plate_info = {
                        'id': plate_count,
                        'bbox': [x, y, x+w, y+h],
                        'confidence': 0.7  # Default confidence
                    }
                    results['detected_plates'].append(plate_info)

        results['plate_count'] = plate_count
        
        # Update session counts
        if plate_count > 0:
            self.plate_count_session = max(self.plate_count_session, plate_count)
            self.total_plates_detected = max(self.total_plates_detected, plate_count)

        # Add summary text
        summary_text = f"License Plates: {plate_count} | Session Total: {self.total_plates_detected}"
        cv2.rectangle(frame, (10, 10), (500, 50), (0, 0, 0), cv2.FILLED)
        cv2.putText(frame, summary_text, (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        return frame, results

    def get_session_stats(self):
        """Get current session statistics"""
        return {
            'total_plates_detected': self.total_plates_detected,
            'max_plates_in_frame': self.plate_count_session
        }
