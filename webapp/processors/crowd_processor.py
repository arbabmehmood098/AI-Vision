import cv2
import numpy as np
import os

class CrowdProcessor:
    def __init__(self):
        # Initialize with basic person detection using OpenCV
        self.current_mode = "low_density"  # Default mode
        self.person_count_session = 0
        self.alert_count = 0
        
        # Try to load person cascade, fallback to alternative method if not available
        self.person_cascade = None
        try:
            # Try different possible paths for the cascade file
            cascade_paths = [
                cv2.data.haarcascades + 'haarcascade_fullbody.xml',
                cv2.data.haarcascades + 'haarcascade_upperbody.xml',
                'haarcascade_fullbody.xml',
                'haarcascade_upperbody.xml'
            ]
            
            for path in cascade_paths:
                if os.path.exists(path):
                    self.person_cascade = cv2.CascadeClassifier(path)
                    print(f"✅ Person cascade loaded from: {path}")
                    break
            
            if self.person_cascade is None:
                print("⚠️ Person cascade not found, using alternative detection method")
                
        except Exception as e:
            print(f"⚠️ Error loading person cascade: {e}")
            self.person_cascade = None

    def set_mode(self, mode):
        """Set the crowd counting mode"""
        if mode in ["low_density", "high_density"]:
            self.current_mode = mode
            return True
        return False

    def reset_session(self):
        """Reset the session storage"""
        self.person_count_session = 0
        self.alert_count = 0
        print("Crowd monitoring session storage reset")

    def process_frame(self, frame):
        """Process a frame for crowd counting"""
        results = {
            'crowd_count': 0,
            'mode': self.current_mode,
            'density_available': True,
            'session_total': self.person_count_session
        }

        if self.current_mode == "low_density":
            return self._process_low_density(frame, results)
        else:
            return self._process_high_density(frame, results)

    def _process_low_density(self, frame, results):
        """Process frame using OpenCV for person detection (low density)"""
        person_count = 0
        
        if self.person_cascade is not None:
            # Use Haar cascade if available
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            people = self.person_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.05, 
                minNeighbors=3, 
                minSize=(50, 100)
            )

            for (x, y, w, h) in people:
                person_count += 1
                
                # Draw bounding box
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Person {person_count}", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        else:
            # Alternative detection using contour analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 800 < area < 10000:  # Person-like size
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = h / float(w)
                    
                    # People typically have vertical orientation
                    if 1.5 < aspect_ratio < 4.0:
                        person_count += 1
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(frame, f"Person {person_count}", (x, y-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

        results['crowd_count'] = person_count
        self.person_count_session = max(self.person_count_session, person_count)
        
        if person_count > 0:
            self.alert_count += person_count

        # Add summary text
        summary_text = f"👥 People Count: {person_count} | Mode: {self.current_mode}"
        cv2.rectangle(frame, (10, 10), (400, 50), (0, 255, 0), cv2.FILLED)
        cv2.putText(frame, summary_text, (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

        return frame, results

    def _process_high_density(self, frame, results):
        """Process frame using basic blob detection for high density estimation"""
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply threshold to detect moving objects
        _, thresh = cv2.threshold(blurred, 50, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by area to estimate people
        person_count = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if 500 < area < 5000:  # Adjust these values based on your camera setup
                person_count += 1
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

        results['crowd_count'] = person_count
        self.person_count_session = max(self.person_count_session, person_count)
        
        if person_count > 0:
            self.alert_count += person_count

        # Add summary text
        summary_text = f"👥 Estimated Crowd: {person_count} | Mode: {self.current_mode}"
        cv2.rectangle(frame, (10, 10), (400, 50), (0, 255, 0), cv2.FILLED)
        cv2.putText(frame, summary_text, (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

        return frame, results

    def get_session_stats(self):
        """Get current session statistics"""
        return {
            'total_people_detected': self.person_count_session,
            'current_mode': self.current_mode,
            'total_alerts': self.alert_count
        }
