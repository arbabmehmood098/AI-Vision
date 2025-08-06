import os
import numpy as np
import cv2
from keras_facenet import FaceNet
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split

embedder = FaceNet()

def load_embeddings_from_repo(dataset_dir):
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
            try:
                image = cv2.resize(image, (160, 160))
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                face_input = np.expand_dims(image_rgb, axis=0)
                embedding = embedder.embeddings(face_input)[0]
                embeddings.append(embedding)
                labels.append(person)
            except Exception as e:
                print(f"[WARNING] Failed to process {img_path}: {e}")
    return np.array(embeddings), np.array(labels)

# === Load data ===
print("[INFO] Loading dataset from repo...")
X, y = load_embeddings_from_repo('face_dataset_1/face_dataset')

# === Optional: split into train and test ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# === Train KNN classifier ===
print("[INFO] Training KNN classifier...")
knn = KNeighborsClassifier(n_neighbors=1, metric='cosine')
knn.fit(X_train, y_train)

# === Save model and embeddings ===
joblib.dump(knn, 'knn_model.pkl')
np.save('known_embeddings.npy', X_train)
np.save('known_names.npy', y_train)
print("[INFO] Saved KNN model and embeddings.")

# === Evaluate ===
print("[INFO] Evaluating on test set...")
y_pred = knn.predict(X_test)
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# === Confusion Matrix ===
unique_labels = sorted(list(set(y)))
cm = confusion_matrix(y_test, y_pred, labels=unique_labels)

sns.heatmap(cm, annot=True, fmt='d', xticklabels=unique_labels, yticklabels=unique_labels, cmap='Blues')
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.title('Confusion Matrix')
plt.tight_layout()
plt.show()
