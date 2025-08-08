import cv2
import numpy as np
from keras_facenet import FaceNet
from ultralytics import YOLO
import joblib
import os

face_recognition_dir = os.path.join(
    os.path.dirname(__file__), '..', '..', 'face_recognition')


class FaceProcessor:
    def __init__(self):
        # Load FaceNet embedder and KNN model
        self.embedder = FaceNet()
        self.knn = joblib.load(os.path.join(
            face_recognition_dir, 'knn_model.pkl'))
        self.label_list = np.load(os.path.join(
            face_recognition_dir, 'known_names.npy'))
        self.yolo = YOLO(os.path.join(face_recognition_dir, 'best.pt'))

        # Session storage for recognized faces (persists across frames)
        self.recognized_people_session = set()  # Store unique recognized names
        self.people_details_session = {}  # Store person details with confidence

    def reset_session(self):
        """Reset the session storage - called when processing starts"""
        self.recognized_people_session.clear()
        self.people_details_session.clear()
        print("Face recognition session storage reset")

    def process_frame(self, frame):
        results = {
            'detected_faces': [],           # Current frame detections
            'recognized_count': 0,          # Current frame recognized count
            'unknown_count': 0,             # Current frame unknown count
            # All unique people this session
            'session_people': list(self.recognized_people_session),
            # Total unique people this session
            'session_count': len(self.recognized_people_session),
            # Details of each person
            'people_details': dict(self.people_details_session)
        }

        # Run YOLO face detection
        yolo_results = self.yolo(frame, verbose=False)[0]
        for box in yolo_results.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            conf = float(box.conf[0])
            # Crop the face from frame
            face = frame[y1:y2, x1:x2]
            if face.size == 0:
                continue
            # Preprocess and get embedding
            face_rgb = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
            face_resized = cv2.resize(face_rgb, (160, 160))
            face_array = np.expand_dims(face_resized, axis=0)
            embedding = self.embedder.embeddings(face_array)[0]
            # Predict using KNN
            distances, indices = self.knn.kneighbors(
                [embedding], n_neighbors=3)
            pred_label = self.knn.predict([embedding])[0]
            confidence = 1 - distances[0][0]
            label = pred_label if confidence > 0.7 else "Unknown"

            color = (0, 255, 0) if label != "Unknown" else (0, 0, 255)

            # Count for current frame
            if label == "Unknown":
                results['unknown_count'] += 1
            else:
                results['recognized_count'] += 1

                # Add to session storage (only for known people, no duplicates)
                if label not in self.recognized_people_session:
                    self.recognized_people_session.add(label)
                    self.people_details_session[label] = {
                        'confidence': confidence,
                        'detection_confidence': conf
                    }
                    print(
                        f"New person recognized: {label} (Session total: {len(self.recognized_people_session)})")
                else:
                    # Update confidence if higher
                    if confidence > self.people_details_session[label]['confidence']:
                        self.people_details_session[label]['confidence'] = confidence
                        self.people_details_session[label]['detection_confidence'] = conf

            # Draw bounding box and label
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{label}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            # Add face info to results
            face_info = {
                'name': label,
                'confidence': float(confidence),
                'bbox': [x1, y1, x2, y2],
                'is_known': label != "Unknown"
            }
            results['detected_faces'].append(face_info)

        # Update session data in results
        results['session_people'] = list(self.recognized_people_session)
        results['session_count'] = len(self.recognized_people_session)
        results['people_details'] = dict(self.people_details_session)

        # Add summary text
        total_faces = len(results['detected_faces'])
        summary_text = f"Faces: {total_faces} | Known: {results['recognized_count']} | Unknown: {results['unknown_count']} | Session: {results['session_count']}"
        cv2.rectangle(frame, (10, 10), (700, 50), (0, 0, 0), cv2.FILLED)
        cv2.putText(frame, summary_text, (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        return frame, results
