import os
import cv2
import uuid
from tqdm import tqdm

# ---- CONFIG ----
SOURCE_DIR = "data"
OUTPUT_DIR = "face_dataset"
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Automatically create label map from folder names
label_names = sorted(os.listdir(SOURCE_DIR))
label_map = {name: idx for idx, name in enumerate(label_names)}

def ensure_dirs():
    for split in ['train', 'valid']:
        for label in label_names:
            os.makedirs(os.path.join(OUTPUT_DIR, split, 'images', label), exist_ok=True)
            os.makedirs(os.path.join(OUTPUT_DIR, split, 'labels', label), exist_ok=True)

def detect_and_label():
    ensure_dirs()
    for label in label_names:
        images = os.listdir(os.path.join(SOURCE_DIR, label))
        split_idx = int(len(images) * 0.8)
        train_imgs = images[:split_idx]
        valid_imgs = images[split_idx:]

        for phase, imgs in zip(['train', 'valid'], [train_imgs, valid_imgs]):
            for img_name in tqdm(imgs, desc=f"{phase}-{label}"):
                img_path = os.path.join(SOURCE_DIR, label, img_name)
                img = cv2.imread(img_path)
                if img is None:
                    continue

                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)

                if len(faces) == 0:
                    continue

                h, w = img.shape[:2]
                new_name = f"{uuid.uuid4().hex}.jpg"
                new_img_path = os.path.join(OUTPUT_DIR, phase, 'images', label, new_name)
                new_lbl_path = new_img_path.replace("images", "labels").replace(".jpg", ".txt")

                cv2.imwrite(new_img_path, img)

                with open(new_lbl_path, 'w') as f:
                    for (x, y, bw, bh) in faces:
                        x_center = (x + bw / 2) / w
                        y_center = (y + bh / 2) / h
                        bw /= w
                        bh /= h
                        class_id = label_map[label]
                        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {bw:.6f} {bh:.6f}\n")

if __name__ == "__main__":
    detect_and_label()
    print("\n✅ DONE! Check the 'face_dataset' folder for YOLO-formatted dataset.")
