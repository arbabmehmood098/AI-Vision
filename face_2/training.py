import os
import numpy as np
import cv2
from keras_facenet import FaceNet
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

embedder = FaceNet()

def load_embeddings_from_cropped(dataset_dir):
    embeddings, labels = [], []
    for person in os.listdir(dataset_dir):
        person_dir = os.path.join(dataset_dir, person)
        if not os.path.isdir(person_dir):
            continue
        for img_name in os.listdir(person_dir):
            img_path = os.path.join(person_dir, img_name)
            image = cv2.imread(img_path)
            if image is None:
                continue
            image = cv2.resize(image, (160, 160))
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            face_input = np.expand_dims(image_rgb, axis=0)
            embedding = embedder.embeddings(face_input)[0]
            embeddings.append(embedding)
            labels.append(person)
    return np.array(embeddings), np.array(labels)

# === Load embeddings ===
print("[INFO] Loading training set...")
X_train, y_train = load_embeddings_from_cropped('data/train')

print("[INFO] Loading validation set...")
X_val, y_val = load_embeddings_from_cropped('data/val')

print("[INFO] Loading test set...")
X_test, y_test = load_embeddings_from_cropped('data/test')

# === Combine train + val ===
X_combined = np.concatenate([X_train, X_val])
y_combined = np.concatenate([y_train, y_val])

# === Train KNN classifier ===
print("[INFO] Training KNN classifier...")
knn = KNeighborsClassifier(n_neighbors=3, metric='cosine')
knn.fit(X_combined, y_combined)

# === Save classifier and embeddings ===
joblib.dump(knn, 'knn_model.pkl')
np.save('known_embeddings.npy', X_combined)
np.save('known_names.npy', y_combined)
print("[INFO] Saved classifier and embeddings.")

# === Evaluate on test set ===
print("[INFO] Evaluating on test set...")
y_pred = knn.predict(X_test)

print("\nClassification Report:\n", classification_report(y_test, y_pred))

# === Confusion Matrix ===
labels = sorted(list(set(y_combined)))
cm = confusion_matrix(y_test, y_pred, labels=labels)

sns.heatmap(cm, annot=True, fmt='d', xticklabels=labels, yticklabels=labels, cmap='Blues')
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.title('Confusion Matrix')
plt.show()
