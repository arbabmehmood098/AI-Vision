import cv2
import numpy as np
import os

class WeaponProcessor:
    def __init__(self):
        # Initialize with basic object detection using OpenCV
        self.weapon_count_session = 0
        self.total_weapons_detected = 0
        self.alert_count = 0

    def reset_session(self):
        """Reset the session storage"""
        self.weapon_count_session = 0
        self.total_weapons_detected = 0
        self.alert_count = 0
        print("Weapon detection session storage reset")

    def process_frame(self, frame):
        """Process a frame for weapon detection"""
        results = {
            'weapon_count': 0,
            'session_total': self.total_weapons_detected,
            'alerts': self.alert_count,
            'detected_weapons': []
        }

        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        weapon_count = 0
        for contour in contours:
            # Filter contours by area and shape (potential weapon-like objects)
            area = cv2.contourArea(contour)
            if 500 < area < 20000:  # Adjust these values based on your camera setup
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / float(h)
                
                # Weapons typically have elongated shapes
                if 1.5 < aspect_ratio < 8.0:
                    weapon_count += 1
                    
                    # Draw bounding box with alert color
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, f"Weapon {weapon_count}", (x, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    
                    # Add weapon info to results
                    weapon_info = {
                        'id': weapon_count,
                        'bbox': [x, y, x+w, y+h],
                        'confidence': 0.6,  # Default confidence
                        'type': 'suspicious_object'
                    }
                    results['detected_weapons'].append(weapon_info)

        results['weapon_count'] = weapon_count
        
        # Update session counts
        if weapon_count > 0:
            self.weapon_count_session = max(self.weapon_count_session, weapon_count)
            self.total_weapons_detected = max(self.total_weapons_detected, weapon_count)
            self.alert_count += weapon_count

        # Add summary text with alert styling
        if weapon_count > 0:
            # Red background for alerts
            summary_text = f"⚠️ WEAPON DETECTED: {weapon_count} | Alerts: {self.alert_count}"
            cv2.rectangle(frame, (10, 10), (500, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, summary_text, (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        else:
            # Green background for safe
            summary_text = f"✅ Safe | Session Total: {self.total_weapons_detected}"
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 255, 0), cv2.FILLED)
            cv2.putText(frame, summary_text, (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

        return frame, results

    def get_session_stats(self):
        """Get current session statistics"""
        return {
            'total_weapons_detected': self.total_weapons_detected,
            'max_weapons_in_frame': self.weapon_count_session,
            'total_alerts': self.alert_count
        }
