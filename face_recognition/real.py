import cv2
import numpy as np
from keras_facenet import FaceNet
import joblib

# === Load KNN classifier and FaceNet embedder ===
print("[INFO] Loading model and embeddings...")
knn = joblib.load('knn_model.pkl')
embedder = FaceNet()

# === Load label list (for consistency in ordering) ===
label_list = np.load('known_names.npy')

# === Face detector (you can replace with your own) ===
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# === Real-time capture ===
cap = cv2.VideoCapture(0)

print("[INFO] Starting webcam...")
while True:
    ret, frame = cap.read()
    if not ret:
        break

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    faces = face_cascade.detectMultiScale(img_rgb, scaleFactor=1.1, minNeighbors=5)

    for (x, y, w, h) in faces:
        face = img_rgb[y:y+h, x:x+w]
        face = cv2.resize(face, (160, 160))
        face_array = np.expand_dims(face, axis=0)
        embedding = embedder.embeddings(face_array)[0]

        # === Predict using KNN ===
        distances, indices = knn.kneighbors([embedding], n_neighbors=1)
        pred_label = knn.predict([embedding])[0]
        confidence = 1 - distances[0][0]  # cosine distance: smaller is better

        # Thresholding based on confidence
        label = pred_label if confidence > 0.85 else 'Unknown'

        # === Draw rectangle and label ===
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, f"{label} ({confidence:.2f})", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow("Real-Time Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
