import cv2
import numpy as np
from keras_facenet import FaceNet
from ultralytics import YOLO  # Make sure you have 'ultralytics' installed
import joblib

# === Load FaceNet embedder and KNN model ===
embedder = FaceNet()
knn = joblib.load('knn_model.pkl')
label_list = np.load('known_names.npy')  # Assuming names were saved

# === Load YOLO face detection model ===
yolo = YOLO("best.pt")  # Replace with your trained face detection weights

# === Initialize webcam ===
cap = cv2.VideoCapture(1)
print("[INFO] Starting webcam with YOLO + FaceNet...")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = yolo(frame)[0]

    for box in results.boxes:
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
        embedding = embedder.embeddings(face_array)[0]

        # Predict using KNN
        distances, indices = knn.kneighbors([embedding], n_neighbors=3)
        pred_label = knn.predict([embedding])[0]
        confidence = 1 - distances[0][0]

        label = pred_label if confidence > 0.7 else "Unknown"

        # Draw results
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{label} ({confidence:.2f})", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.imshow("YOLO + FaceNet Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
