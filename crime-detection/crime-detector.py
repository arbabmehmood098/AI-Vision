import cv2
import numpy as np
from keras.models import load_model

# Load your trained model
model = load_model("crime-detection.h5")

# Final label list (after removing 5 classes)
labels = [
    'Abuse',
    'Assault',
    'Burglary',
    'Explosion',
    'Fighting',
    'NormalVideos',
    'Shooting',
    'Shoplifting',
    'Stealing'
]

# Start webcam or use a video file
# Change to "video.mp4" if needed
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Convert to grayscale and resize to (48, 48)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    img = cv2.resize(gray, (48, 48))
    img = img.astype("float32") / 255.0
    img = np.expand_dims(img, axis=-1)  # (48, 48, 1)
    img = np.expand_dims(img, axis=0)   # (1, 48, 48, 1)

    # Predict
    preds = model.predict(img, verbose=0)
    class_index = np.argmax(preds)
    class_label = labels[class_index]
    confidence = preds[0][class_index]

    # Display prediction
    text = f"{class_label} ({confidence:.2f})"
    color = (0, 255, 0) if class_label == "NormalVideos" else (0, 0, 255)
    cv2.putText(frame, text, (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    cv2.imshow("Crime Detection", frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
