import cv2
import numpy as np
import torch
import easyocr
import re
from ultralytics import YOLO


class ANPRProcessor:
    def __init__(self, model_path='../../anpr/best.pt', confidence_threshold=0.3):
        """Initialize the ANPR processor using YOLOv8 and EasyOCR"""
        try:
            self.model = YOLO(model_path)
            self.confidence_threshold = confidence_threshold
            print(f"✅ YOLOv8 model loaded (conf={confidence_threshold})")
        except Exception as e:
            print(f"❌ Failed to load YOLOv8 model: {e}")
            self.model = None

        try:
            self.ocr_reader = easyocr.Reader(
                ['en'], gpu=torch.cuda.is_available())
            print(f"✅ EasyOCR initialized (GPU: {torch.cuda.is_available()})")
        except Exception as e:
            print(f"❌ Failed to initialize EasyOCR: {e}")
            self.ocr_reader = None

        # Session storage for detected plates (persists across frames)
        self.detected_plates_session = set()  # Store unique plate texts
        self.plate_details_session = {}  # Store plate details with confidence

    def reset_session(self):
        """Reset the session storage - called when processing starts"""
        self.detected_plates_session.clear()
        self.plate_details_session.clear()
        print("ANPR session storage reset")

    def validate_text(self, text):
        cleaned = re.sub(r'[^A-Za-z0-9\-\s]', '', text).strip().upper()
        cleaned = re.sub(r'\s+', ' ', cleaned)
        patterns = [
            r'^[A-Z]{2,3}[-\s]?\d{3,4}$',
            r'^[A-Z]{3}[-\s]?\d{2,3}[A-Z]?$',
            r'^[A-Z]{2}[-\s]?\d{2,4}[-\s]?[A-Z]?$'
        ]
        for pattern in patterns:
            if re.match(pattern, cleaned):
                return cleaned
        if len(cleaned) >= 6 and re.match(r'^[A-Z]{3}\d{3,4}$', cleaned):
            return cleaned[:3] + '-' + cleaned[3:]
        if 4 <= len(cleaned) <= 8:
            return cleaned
        return "NOT_DETECTED"

    def crop_plate(self, image, x1, y1, x2, y2, pad=0.1):
        h, w = image.shape[:2]
        pad_x = int((x2 - x1) * pad)
        pad_y = int((y2 - y1) * pad)
        x1 = max(0, x1 - pad_x)
        y1 = max(0, y1 - pad_y)
        x2 = min(w, x2 + pad_x)
        y2 = min(h, y2 + pad_y)
        return image[y1:y2, x1:x2]

    def preprocess_plate(self, image):
        gray = cv2.cvtColor(
            image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
        if gray.shape[1] < 200:
            scale = 200 / gray.shape[1]
            gray = cv2.resize(gray, (200, int(gray.shape[0] * scale)))
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(blur)
        return cv2.bilateralFilter(enhanced, 9, 75, 75)

    def run_ocr(self, image):
        if image is None or image.size == 0:
            return "NOT_DETECTED", 0.0

        methods = [
            ("Preprocessed", self.preprocess_plate(image)),
            ("Gray", cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
             if image.ndim == 3 else image)
        ]

        best_text, best_conf = "NOT_DETECTED", 0.0
        for name, img in methods:
            try:
                results = self.ocr_reader.readtext(img, detail=1, paragraph=False,
                                                   allowlist='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ -',
                                                   width_ths=0.7, height_ths=0.7)
                for _, text, conf in results:
                    validated = self.validate_text(text)
                    if validated != "NOT_DETECTED" and conf > best_conf:
                        best_text, best_conf = validated, conf
            except:
                continue
        return best_text, best_conf

    def _process_yolov8_results(self, results):
        detections = []
        for result in results:
            if result.boxes is not None and len(result.boxes) > 0:
                boxes = result.boxes.xyxy.cpu().numpy()
                confs = result.boxes.conf.cpu().numpy()
                for box, conf in zip(boxes, confs):
                    if conf >= self.confidence_threshold:
                        x1, y1, x2, y2 = map(int, box)
                        detections.append({
                            'bbox': (x1, y1, x2, y2),
                            'confidence': float(conf)
                        })
        return detections

    def process_frame(self, frame):
        results = {
            'detected_plates': [],  # Current frame detections
            'plate_count': 0,       # Current frame count
            # All unique plates this session
            'session_plates': list(self.detected_plates_session),
            # Total unique plates this session
            'session_count': len(self.detected_plates_session)
        }

        if self.model is None or self.ocr_reader is None:
            return frame, results

        detections_raw = self.model(frame)
        detections = self._process_yolov8_results(detections_raw)

        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            yolo_conf = det['confidence']
            plate_img = self.crop_plate(frame, x1, y1, x2, y2)
            text, ocr_conf = self.run_ocr(plate_img)

            if text != "NOT_DETECTED" and ocr_conf > 0.5:
                # Add to current frame results
                results['detected_plates'].append({
                    'text': text,
                    'confidence': ocr_conf,
                    'yolo_confidence': yolo_conf,
                    'bbox': [x1, y1, x2, y2]
                })

                # Add to session storage (no duplicates)
                if text not in self.detected_plates_session:
                    self.detected_plates_session.add(text)
                    self.plate_details_session[text] = {
                        'confidence': ocr_conf,
                        'yolo_confidence': yolo_conf
                    }
                    print(
                        f"New plate detected: {text} (Session total: {len(self.detected_plates_session)})")
                else:
                    # Update confidence if higher
                    if ocr_conf > self.plate_details_session[text]['confidence']:
                        self.plate_details_session[text]['confidence'] = ocr_conf
                        self.plate_details_session[text]['yolo_confidence'] = yolo_conf

                # Draw on frame
                color = (0, 255, 0)
                label = f"{text} ({ocr_conf:.2f})"
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(frame, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Update results with session data
        results['plate_count'] = len(results['detected_plates'])
        results['session_plates'] = list(self.detected_plates_session)
        results['session_count'] = len(self.detected_plates_session)
        results['plate_details'] = dict(self.plate_details_session)

        return frame, results
