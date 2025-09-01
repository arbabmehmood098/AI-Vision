import cv2
import numpy as np
import os

class VehicleProcessor:
    def __init__(self):
        # Initialize with basic vehicle detection using OpenCV
        self.vehicle_count_session = 0
        self.total_vehicles_detected = 0
        self.alert_count = 0
        
        # Try to load car cascade, fallback to alternative method if not available
        self.car_cascade = None
        try:
            # Try different possible paths for the cascade file
            cascade_paths = [
                cv2.data.haarcascades + 'haarcascade_car.xml',
                cv2.data.haarcascades + 'haarcascade_cars.xml',
                'haarcascade_car.xml',
                'haarcascade_cars.xml'
            ]
            
            for path in cascade_paths:
                if os.path.exists(path):
                    self.car_cascade = cv2.CascadeClassifier(path)
                    print(f"✅ Car cascade loaded from: {path}")
                    break
            
            if self.car_cascade is None:
                print("⚠️ Car cascade not found, using alternative detection method")
                
        except Exception as e:
            print(f"⚠️ Error loading car cascade: {e}")
            self.car_cascade = None

    def reset_session(self):
        """Reset the session storage"""
        self.vehicle_count_session = 0
        self.total_vehicles_detected = 0
        self.alert_count = 0
        print("Vehicle detection session storage reset")

    def process_frame(self, frame):
        """Process a frame for vehicle detection and counting"""
        results = {
            'vehicle_count': 0,
            'session_total': self.total_vehicles_detected,
            'alerts': self.alert_count,
            'detected_vehicles': []
        }

        vehicle_count = 0
        
        if self.car_cascade is not None:
            # Use Haar cascade if available
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            vehicles = self.car_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=3, 
                minSize=(50, 50)
            )
            
            for (x, y, w, h) in vehicles:
                vehicle_count += 1
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Vehicle {vehicle_count}", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                vehicle_info = {
                    'id': vehicle_count,
                    'bbox': [x, y, x+w, y+h],
                    'confidence': 0.7,
                    'type': 'vehicle'
                }
                results['detected_vehicles'].append(vehicle_info)
        else:
            # Alternative detection using contour analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 1000 < area < 50000:  # Vehicle-like size
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = w / float(h)
                    
                    # Vehicles typically have rectangular shapes
                    if 1.2 < aspect_ratio < 3.0:
                        vehicle_count += 1
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(frame, f"Vehicle {vehicle_count}", (x, y-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                        
                        vehicle_info = {
                            'id': vehicle_count,
                            'bbox': [x, y, x+w, y+h],
                            'confidence': 0.5,
                            'type': 'vehicle'
                        }
                        results['detected_vehicles'].append(vehicle_info)

        results['vehicle_count'] = vehicle_count
        
        # Update session counts
        if vehicle_count > 0:
            self.vehicle_count_session = max(self.vehicle_count_session, vehicle_count)
            self.total_vehicles_detected = max(self.total_vehicles_detected, vehicle_count)
            self.alert_count += vehicle_count

        # Add summary text
        if vehicle_count > 0:
            summary_text = f"🚗 Vehicles: {vehicle_count} | Session Total: {self.total_vehicles_detected}"
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 255, 0), cv2.FILLED)
            cv2.putText(frame, summary_text, (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        else:
            summary_text = f"✅ No Vehicles | Session Total: {self.total_vehicles_detected}"
            cv2.rectangle(frame, (10, 10), (350, 50), (0, 255, 0), cv2.FILLED)
            cv2.putText(frame, summary_text, (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

        return frame, results

    def get_session_stats(self):
        """Get current session statistics"""
        return {
            'total_vehicles_detected': self.total_vehicles_detected,
            'max_vehicles_in_frame': self.vehicle_count_session,
            'total_alerts': self.alert_count
        }
