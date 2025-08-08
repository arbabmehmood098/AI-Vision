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

        # NEW: Enhanced features
        self.ocr_cache = {}  # Cache for OCR results to avoid re-processing same plates
        self.plate_detections_buffer = []  # Buffer for quality-based processing
        self.text_votes = {}  # Voting system for consensus
        self.frame_counter = 0

    def reset_session(self):
        """Reset the session storage - called when processing starts"""
        self.detected_plates_session.clear()
        self.plate_details_session.clear()
        self.ocr_cache.clear()
        self.plate_detections_buffer.clear()
        self.text_votes.clear()
        self.frame_counter = 0
        print("ANPR session storage reset")

    def validate_text(self, text):
        # Remove non-alphanumeric characters except dash and space
        cleaned = re.sub(r'[^A-Za-z0-9\s\-]', '', text).upper()

        # Normalize to a consistent format: remove spaces/dashes
        normalized = re.sub(r'[\s\-]', '', cleaned)

        # Match 1–4 letters followed by 1–4 digits
        match = re.match(r'^([A-Z]{1,4})(\d{1,4})$', normalized)
        if match:
            prefix, number = match.groups()
            return f"{prefix}-{number}"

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

    def calculate_plate_quality(self, plate_image):
        """NEW: Calculate quality score for plate selection"""
        try:
            if plate_image is None or plate_image.size == 0:
                return 0

            if len(plate_image.shape) == 3:
                gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = plate_image

            # Sharpness (Laplacian variance)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

            # Contrast
            contrast = gray.std()

            # Size factor
            size_factor = gray.shape[0] * gray.shape[1]

            # Brightness score (prefer well-lit plates)
            mean_brightness = gray.mean()
            brightness_score = 255 - abs(mean_brightness - 128)

            # Combined quality score
            quality_score = (laplacian_var * 0.4 + contrast * 0.3 +
                             size_factor * 0.0001 + brightness_score * 0.3)

            return quality_score
        except Exception as e:
            return 0

    def run_ocr(self, image):
        """Enhanced OCR with caching"""
        if image is None or image.size == 0:
            return "NOT_DETECTED", 0.0

        # NEW: Create cache key based on image characteristics
        cache_key = f"{image.shape}_{np.mean(image):.2f}"
        if cache_key in self.ocr_cache:
            return self.ocr_cache[cache_key]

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

        # NEW: Cache the result
        result = (best_text, best_conf)
        self.ocr_cache[cache_key] = result
        return result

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

    def _add_to_detection_buffer(self, plate_image, yolo_conf, bbox):
        """NEW: Add detection to buffer with quality scoring"""
        quality_score = self.calculate_plate_quality(plate_image)

        detection_data = {
            'frame_number': self.frame_counter,
            'yolo_confidence': yolo_conf,
            'quality_score': quality_score,
            'bbox': bbox,
            'plate_image': plate_image.copy() if plate_image is not None else None
        }

        self.plate_detections_buffer.append(detection_data)

        # Keep buffer size manageable (last 20 detections)
        if len(self.plate_detections_buffer) > 20:
            self.plate_detections_buffer.pop(0)

    def _process_top_quality_detections(self):
        """NEW: Process top quality detections for final OCR"""
        if not self.plate_detections_buffer:
            return []

        # Sort by quality score and take top 5
        sorted_detections = sorted(self.plate_detections_buffer,
                                   key=lambda x: x['quality_score'], reverse=True)
        top_detections = sorted_detections[:min(5, len(sorted_detections))]

        processed_results = []
        for detection in top_detections:
            if detection['plate_image'] is not None:
                text, ocr_conf = self.run_ocr(detection['plate_image'])

                result = {
                    'text': text,
                    'ocr_confidence': ocr_conf,
                    'yolo_confidence': detection['yolo_confidence'],
                    'quality_score': detection['quality_score'],
                    'frame_number': detection['frame_number'],
                    'bbox': detection['bbox']
                }
                processed_results.append(result)

                # NEW: Add to voting system
                if text != "NOT_DETECTED":
                    normalized_text = text.replace(
                        ' ', '').replace('-', '').upper()
                    self.text_votes[normalized_text] = self.text_votes.get(
                        normalized_text, 0) + 1

        return processed_results

    def _get_consensus_result(self):
        """NEW: Get consensus result from voting system"""
        if not self.text_votes:
            return None

        # Get most voted text
        most_common_text = max(self.text_votes.keys(), key=self.text_votes.get)
        vote_count = self.text_votes[most_common_text]

        # Format back to readable format (add hyphen if needed)
        if len(most_common_text) >= 6 and re.match(r'^[A-Z]{3}\d{3,4}$', most_common_text):
            formatted_text = most_common_text[:3] + '-' + most_common_text[3:]
        else:
            formatted_text = most_common_text

        return {
            'text': formatted_text,
            'votes': vote_count,
            'total_votes': sum(self.text_votes.values()),
            'confidence_ratio': vote_count / sum(self.text_votes.values())
        }

    def process_frame(self, frame):
        self.frame_counter += 1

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

            # NEW: Add to quality-based buffer
            self._add_to_detection_buffer(
                plate_img, yolo_conf, (x1, y1, x2, y2))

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

        # NEW: Process top quality detections every 10 frames for consensus
        if self.frame_counter % 10 == 0:
            quality_results = self._process_top_quality_detections()
            consensus = self._get_consensus_result()

            if consensus and consensus['confidence_ratio'] >= 0.6:  # 60% consensus
                print(
                    f"🗳️ Consensus: '{consensus['text']}' ({consensus['votes']}/{consensus['total_votes']} votes)")

                # Add consensus result to session if not already present
                if consensus['text'] not in self.detected_plates_session:
                    self.detected_plates_session.add(consensus['text'])
                    self.plate_details_session[consensus['text']] = {
                        'confidence': consensus['confidence_ratio'],
                        'yolo_confidence': 0.9,  # High confidence for consensus
                        'consensus': True
                    }

        # Update results with session data
        results['plate_count'] = len(results['detected_plates'])
        results['session_plates'] = list(self.detected_plates_session)
        results['session_count'] = len(self.detected_plates_session)
        results['plate_details'] = dict(self.plate_details_session)

        # NEW: Add enhanced features to results
        results['cache_size'] = len(self.ocr_cache)
        results['buffer_size'] = len(self.plate_detections_buffer)
        results['voting_entries'] = len(self.text_votes)
        results['frame_number'] = self.frame_counter

        return frame, results
