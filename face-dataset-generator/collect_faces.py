import cv2
import os
import time
import uuid

DURATION = 30  # Seconds to record faces
CLASS_NAME = "fahad"  # Change this for each person
SAVE_DIR = os.path.join("data", CLASS_NAME)
os.makedirs(SAVE_DIR, exist_ok=True)

cap = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

print(f"[INFO] Collecting data for {CLASS_NAME}…")

start_time = time.time()
count = 0

while time.time() - start_time < DURATION:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face_img = frame[y:y+h, x:x+w]
        face_img = cv2.resize(face_img, (160, 160))
        filename = os.path.join(SAVE_DIR, f"{uuid.uuid4().hex}.jpg")
        cv2.imwrite(filename, face_img)
        count += 1

    cv2.imshow("Collecting Faces", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"[INFO] Collected {count} face images in {SAVE_DIR}")
