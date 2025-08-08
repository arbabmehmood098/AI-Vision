import cv2
import torch
import easyocr
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image
import os
import re
import matplotlib

# CRITICAL FIX: Import ultralytics YOLO instead of using torch.hub
from ultralytics import YOLO

matplotlib.use('TkAgg')


class NumberPlateOCR:
    def __init__(self, model_path, confidence_threshold=0.5):
        """
        Initialize the Number Plate OCR system for YOLOv8
        """
        # FIXED: Load YOLO model properly for YOLOv8
        try:
            # Use ultralytics YOLO instead of torch.hub
            self.model = YOLO(model_path)
            self.model.conf = confidence_threshold
            print(
                f"✅ YOLOv8 model loaded successfully with confidence threshold: {confidence_threshold}")
        except Exception as e:
            print(f"❌ Error loading YOLOv8 model: {e}")
            raise

        # Initialize OCR reader
        try:
            self.ocr_reader = easyocr.Reader(
                ['en'], gpu=torch.cuda.is_available())
            print(f"✅ EasyOCR initialized (GPU: {torch.cuda.is_available()})")
        except Exception as e:
            print(f"❌ Error initializing OCR: {e}")
            raise

        # Cache for OCR results to avoid re-processing same plates
        self.ocr_cache = {}
        self.detected_texts = []  # Store all detected texts for consistent display

    def validate_license_plate_text(self, text):
        """
        Validate and clean license plate text with Pakistani patterns
        """
        if not text or text == "NOT_DETECTED":
            return text

        # Clean the text
        cleaned = re.sub(r'[^A-Za-z0-9\-\s]', '', text).strip().upper()
        cleaned = re.sub(r'\s+', ' ', cleaned)

        # Pakistani license plate patterns
        patterns = [
            r'^[A-Z]{2,3}[-\s]?\d{3,4}$',
            r'^[A-Z]{3}[-\s]?\d{2,3}[A-Z]?$',
            r'^[A-Z]{2}[-\s]?\d{2,4}[-\s]?[A-Z]?$',
        ]

        # Check if it matches any pattern
        for pattern in patterns:
            if re.match(pattern, cleaned):
                return cleaned

        # Try to fix common issues
        if len(cleaned) >= 6 and re.match(r'^[A-Z]{3}\d{3,4}$', cleaned):
            fixed = cleaned[:3] + '-' + cleaned[3:]
            print(f"   🔧 Added missing hyphen: '{cleaned}' -> '{fixed}'")
            return fixed

        # If reasonable length, return as is
        if 4 <= len(cleaned) <= 8:
            return cleaned

        return "NOT_DETECTED"

    def crop_plate_with_padding(self, image, bbox, padding_percent=0.1):
        """
        Crop the license plate with appropriate padding
        """
        x1, y1, x2, y2 = bbox

        # Add padding
        width = x2 - x1
        height = y2 - y1
        pad_x = int(width * padding_percent)
        pad_y = int(height * padding_percent)

        # Ensure coordinates are within image bounds
        x1_pad = max(0, x1 - pad_x)
        y1_pad = max(0, y1 - pad_y)
        x2_pad = min(image.shape[1], x2 + pad_x)
        y2_pad = min(image.shape[0], y2 + pad_y)

        cropped = image[y1_pad:y2_pad, x1_pad:x2_pad]
        return cropped, (x1_pad, y1_pad, x2_pad, y2_pad)

    def preprocess_license_plate(self, plate_image):
        """
        Enhanced preprocessing for license plates
        """
        # Convert to grayscale if needed
        if len(plate_image.shape) == 3:
            gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
        else:
            gray = plate_image.copy()

        # Resize for better OCR performance
        height, width = gray.shape
        if width < 200:
            scale = 200 / width
            new_width = 200
            new_height = int(height * scale)
            gray = cv2.resize(gray, (new_width, new_height),
                              interpolation=cv2.INTER_CUBIC)

        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)

        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(blurred)

        # Apply bilateral filter to preserve edges while reducing noise
        filtered = cv2.bilateralFilter(enhanced, 9, 75, 75)

        return filtered

    def extract_text_with_multiple_methods(self, plate_image):
        """
        Try multiple OCR approaches with enhanced validation
        """
        if plate_image is None or plate_image.size == 0:
            return "NOT_DETECTED", 0.0, "None"

        # Create a cache key based on image characteristics
        cache_key = f"{plate_image.shape}_{np.mean(plate_image):.2f}"
        if cache_key in self.ocr_cache:
            return self.ocr_cache[cache_key]

        print(f"📏 Processing plate size: {plate_image.shape}")

        # Preprocess the image
        processed = self.preprocess_license_plate(plate_image)

        # Try different image versions
        methods = [
            ("Preprocessed", processed),
            ("Original_Gray", cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
             if len(plate_image.shape) == 3 else plate_image),
        ]

        best_text = ""
        best_confidence = 0
        best_method = ""

        for method_name, img in methods:
            try:
                print(f"🔍 Trying method: {method_name}")

                # Configure EasyOCR for license plates
                results = self.ocr_reader.readtext(
                    img,
                    allowlist='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ -',
                    width_ths=0.7,
                    height_ths=0.7,
                    paragraph=False,
                    detail=1
                )

                print(f"   Found {len(results)} text regions")

                # Process all detected text regions
                valid_texts = []
                for bbox, text, conf in results:
                    cleaned_text = re.sub(
                        r'[^A-Za-z0-9\s\-]', '', text).strip().upper()
                    print(
                        f"   Raw text: '{text}' -> Cleaned: '{cleaned_text}' (conf: {conf:.3f})")

                    # Filter by length and confidence
                    if 3 <= len(cleaned_text) <= 10 and conf > 0.3:
                        valid_texts.append((cleaned_text, conf))

                if valid_texts:
                    # Sort by confidence and take the best
                    valid_texts.sort(key=lambda x: x[1], reverse=True)
                    final_text = valid_texts[0][0]
                    avg_conf = valid_texts[0][1]

                    print(
                        f"   ✅ Best result: '{final_text}' (conf: {avg_conf:.3f})")

                    if avg_conf > best_confidence:
                        best_text = final_text
                        best_confidence = avg_conf
                        best_method = method_name

            except Exception as e:
                print(f"   ❌ Error in {method_name}: {e}")
                continue

        # Validate and clean the final result
        if best_text:
            validated_text = self.validate_license_plate_text(best_text)
            if validated_text != best_text:
                print(
                    f"   🔧 Validation changed: '{best_text}' -> '{validated_text}'")
                best_text = validated_text

        result_text = best_text if best_text and best_text != "NOT_DETECTED" else "NOT_DETECTED"
        print(
            f"🎯 Final OCR result: '{result_text}' (conf: {best_confidence:.3f}, method: {best_method})")

        # Cache the result
        result = (result_text, best_confidence, best_method)
        self.ocr_cache[cache_key] = result

        return result

    def calculate_plate_quality(self, plate_image):
        """Calculate quality score for plate selection"""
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
            print(f"Error calculating quality: {e}")
            return 0

    # FIXED: Updated detection processing for YOLOv8 result format
    def _process_yolov8_results(self, results):
        """
        Process YOLOv8 results (different format from YOLOv5)
        """
        detections = []

        # YOLOv8 returns Results objects
        for result in results:
            if result.boxes is not None and len(result.boxes) > 0:
                # Get bounding boxes and confidence scores
                boxes = result.boxes.xyxy.cpu().numpy()  # x1, y1, x2, y2
                confidences = result.boxes.conf.cpu().numpy()

                for box, conf in zip(boxes, confidences):
                    x1, y1, x2, y2 = map(int, box)
                    detections.append({
                        'bbox': (x1, y1, x2, y2),
                        'confidence': float(conf)
                    })

        return detections

    def draw_detection_on_frame(self, frame, detections_with_text):
        """
        Draw bounding boxes and text on frame
        """
        annotated_frame = frame.copy()

        # Draw detected texts at top left corner
        if self.detected_texts:
            y_offset = 30
            # Show last 5 detections
            for i, text_info in enumerate(self.detected_texts[-5:]):
                if text_info['text'] != "NOT_DETECTED":
                    label = f"Plate {i+1}: {text_info['text']} ({text_info['confidence']:.2f})"
                    cv2.putText(annotated_frame, label, (10, y_offset),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    y_offset += 30

        # Draw bounding boxes and individual text for current frame
        for detection in detections_with_text:
            x1, y1, x2, y2 = detection['bbox']
            text = detection['text']
            yolo_conf = detection['yolo_confidence']
            ocr_conf = detection['ocr_confidence']

            # Choose color based on detection quality
            if text != "NOT_DETECTED":
                color = (0, 255, 0)  # Green for successful detection
                label = f"{text} (Y:{yolo_conf:.2f} O:{ocr_conf:.2f})"
            else:
                # Orange for failed OCR but detected plate
                color = (0, 165, 255)
                label = f"Plate detected (Y:{yolo_conf:.2f})"

            # Draw bounding box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 3)

            # Draw text label near the bounding box
            label_size = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            cv2.rectangle(annotated_frame, (x1, y1 - label_size[1] - 10),
                          (x1 + label_size[0], y1), color, -1)
            cv2.putText(annotated_frame, label, (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        return annotated_frame

    def process_image(self, image_path, show_result=True):
        """Process a single image with YOLOv8"""
        image = cv2.imread(image_path)
        if image is None:
            print(f"❌ Could not load image: {image_path}")
            return None

        print(f"\n🖼️  PROCESSING IMAGE: {Path(image_path).name}")

        # FIXED: Use YOLOv8 prediction method
        results = self.model(image)
        detections = self._process_yolov8_results(results)

        extracted_texts = []

        if detections:
            print(f"✅ Found {len(detections)} plate(s)")

            for detection in detections:
                x1, y1, x2, y2 = detection['bbox']
                confidence = detection['confidence']

                plate_crop, _ = self.crop_plate_with_padding(
                    image, (x1, y1, x2, y2))
                text, ocr_conf, method = self.extract_text_with_multiple_methods(
                    plate_crop)

                extracted_texts.append({
                    'text': text,
                    'yolo_confidence': confidence,
                    'ocr_confidence': ocr_conf,
                    'method': method,
                    'bbox': (x1, y1, x2, y2),
                    'plate_image': plate_crop
                })

                # Draw on image
                color = (0, 255, 0) if text != "NOT_DETECTED" else (0, 0, 255)
                cv2.rectangle(image, (x1, y1), (x2, y2), color, 3)
                cv2.putText(image, f"{text} ({confidence:.2f})", (x1, y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        if show_result and extracted_texts:
            valid_results = [
                r for r in extracted_texts if r['text'] != "NOT_DETECTED"]
            if valid_results:
                best_result = max(
                    valid_results, key=lambda x: x['ocr_confidence'])
                plt.figure(figsize=(12, 8))
                plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                plt.title(
                    f"🔤 DETECTED: '{best_result['text']}' 🔤", fontsize=16, fontweight='bold')
                plt.axis('off')
                plt.show()

        return extracted_texts

    # FIXED: Updated process_video method for YOLOv8
    def process_video(self, video_path, output_video_path=None, frame_skip=5, show_best_plates=True):
        """Process video with YOLOv8 detection"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"❌ Could not open video: {video_path}")
            return None

        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        print(f"\n🎬 PROCESSING VIDEO: {Path(video_path).name}")
        print(
            f"📊 Video info: {total_frames} frames, {fps} FPS, {width}x{height}")
        print(f"⚙️  Processing every {frame_skip} frames")

        # Setup video writer if needed
        if output_video_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(
                output_video_path, fourcc, fps, (width, height))

        frame_count = 0
        plate_detections = []
        processed_frames = 0
        self.detected_texts = []

        print(f"\n🔄 Starting frame processing...")

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            current_frame_detections = []

            # Process every nth frame for OCR
            if frame_count % frame_skip == 0:
                processed_frames += 1
                print(
                    f"\n📍 Processing frame {frame_count} ({processed_frames} processed)")

                try:
                    # FIXED: Use YOLOv8 prediction
                    results = self.model(frame)
                    detections = self._process_yolov8_results(results)

                    if detections:
                        print(f"✅ Found {len(detections)} plate detection(s)")

                        for detection in detections:
                            x1, y1, x2, y2 = detection['bbox']
                            confidence = detection['confidence']

                            detection_result = self._process_detection(
                                frame, x1, y1, x2, y2, confidence, frame_count, plate_detections)
                            if detection_result:
                                current_frame_detections.append(
                                    detection_result)
                    else:
                        print(f"❌ No plates detected in frame {frame_count}")

                except Exception as e:
                    print(f"❌ Error processing frame {frame_count}: {e}")

            # Always detect plates for drawing
            else:
                try:
                    results = self.model(frame)
                    detections = self._process_yolov8_results(results)

                    if detections:
                        for detection in detections:
                            x1, y1, x2, y2 = detection['bbox']
                            confidence = detection['confidence']

                            current_frame_detections.append({
                                'bbox': (x1, y1, x2, y2),
                                'text': "Processing...",
                                'yolo_confidence': confidence,
                                'ocr_confidence': 0.0
                            })
                except:
                    pass

            # Draw annotations on frame
            if output_video_path:
                display_frame = self.draw_detection_on_frame(
                    frame, current_frame_detections)

                # Add frame counter
                cv2.putText(display_frame, f"Frame: {frame_count}", (width - 200, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                out.write(display_frame)

            frame_count += 1

            # Progress update
            if frame_count % (frame_skip * 10) == 0:
                progress = (frame_count / total_frames) * 100
                print(
                    f"⏳ Progress: {frame_count}/{total_frames} frames ({progress:.1f}%)")

        cap.release()
        if output_video_path:
            out.release()

        print(f"\n🔍 Total plate detections found: {len(plate_detections)}")

        if len(plate_detections) == 0:
            print("❌ No plates detected in entire video")
            return []

        # Process results (same as before)
        plate_detections.sort(key=lambda x: x['quality_score'], reverse=True)
        top_detections = plate_detections[:min(5, len(plate_detections))]

        print(
            f"🎯 Processing OCR on top {len(top_detections)} quality detections...")

        final_results = []
        text_votes = {}

        for i, detection in enumerate(top_detections):
            print(
                f"\n📋 OCR Processing {i+1}/{len(top_detections)} (Frame {detection['frame_number']}):")

            text, ocr_conf, method = self.extract_text_with_multiple_methods(
                detection['plate_image'])

            result = {
                'frame_number': detection['frame_number'],
                'text': text,
                'ocr_confidence': ocr_conf,
                'yolo_confidence': detection['yolo_confidence'],
                'quality_score': detection['quality_score'],
                'method': method,
                'bbox': detection['bbox'],
                'plate_image': detection['plate_image']
            }

            final_results.append(result)

            # Vote counting
            if text != "NOT_DETECTED":
                normalized_text = text.replace(
                    ' ', '').replace('-', '').upper()
                text_votes[normalized_text] = text_votes.get(
                    normalized_text, 0) + 1
                print(f"✅ Valid text detected: '{text}'")

        # Determine final result
        if text_votes:
            most_common_text = max(text_votes.keys(), key=text_votes.get)
            vote_count = text_votes[most_common_text]

            print(f"\n🗳️  VOTING RESULTS:")
            for text, votes in sorted(text_votes.items(), key=lambda x: x[1], reverse=True):
                print(f"   '{text}': {votes} votes")

            print(f"\n🏆 WINNER: '{most_common_text}' with {vote_count} votes")

            # Find best quality detection with the winning text
            matching_results = [r for r in final_results
                                if r['text'].replace(' ', '').replace('-', '').upper() == most_common_text]

            if matching_results:
                best_result = max(matching_results,
                                  key=lambda x: x['quality_score'])
                print(
                    f"🎯 Best frame: {best_result['frame_number']} (Quality: {best_result['quality_score']:.1f})")

                if show_best_plates:
                    self._display_result(
                        best_result, most_common_text, vote_count, len(final_results))
        else:
            print("\n❌ No valid text detected in any frame")

        return final_results

    def _process_detection(self, frame, x1, y1, x2, y2, confidence, frame_count, plate_detections):
        """Helper method to process a single detection"""
        print(
            f"   Detection: bbox=({x1},{y1},{x2},{y2}), conf={confidence:.3f}")

        # Crop the license plate
        plate_crop, crop_coords = self.crop_plate_with_padding(
            frame, (x1, y1, x2, y2))

        if plate_crop is not None and plate_crop.size > 0:
            # Calculate quality score
            quality = self.calculate_plate_quality(plate_crop)

            # Perform OCR
            text, ocr_conf, method = self.extract_text_with_multiple_methods(
                plate_crop)

            # Store detection for final analysis
            detection_data = {
                'frame_number': frame_count,
                'yolo_confidence': confidence,
                'quality_score': quality,
                'bbox': (x1, y1, x2, y2),
                'plate_image': plate_crop.copy()
            }
            plate_detections.append(detection_data)

            # Add to detected texts for display
            if text != "NOT_DETECTED":
                text_info = {
                    'text': text,
                    'confidence': ocr_conf,
                    'frame': frame_count
                }
                self.detected_texts.append(text_info)
                # Keep only recent detections to avoid clutter
                if len(self.detected_texts) > 10:
                    self.detected_texts.pop(0)

            print(
                f"   ✅ Stored detection with quality score: {quality:.1f}, OCR: '{text}'")

            # Return detection info for current frame drawing
            return {
                'bbox': (x1, y1, x2, y2),
                'text': text,
                'yolo_confidence': confidence,
                'ocr_confidence': ocr_conf
            }
        else:
            print(f"   ❌ Failed to crop plate")
            return None

    def _display_result(self, best_result, text, vote_count, total_results):
        """Display the final result"""
        try:
            plt.figure(figsize=(12, 8))
            plt.imshow(cv2.cvtColor(
                best_result['plate_image'], cv2.COLOR_BGR2RGB))
            plt.title(f"🔤 DETECTED: '{text}' 🔤\n🗳️ Votes: {vote_count}/{total_results} | Quality: {best_result['quality_score']:.1f}",
                      fontsize=16, fontweight='bold', color='darkgreen')
            plt.axis('off')
            plt.tight_layout()
            plt.show()

            print(f"✅ FINAL RESULT: '{text}'")
        except Exception as e:
            print(f"Error displaying result: {e}")


# FIXED: Updated main execution with correct model path
if __name__ == "__main__":
    # Initialize the OCR system with YOLOv8 trained model
    ocr_system = NumberPlateOCR(
        model_path="best.pt",  # Updated path
        confidence_threshold=0.3  # Lowered threshold for better detection
    )

    print("🚀 ENHANCED LICENSE PLATE OCR SYSTEM (YOLOv8)")
    print("="*60)

    # Choose processing mode
    print("\n📋 Select processing mode:")
    print("1. Process video file")
    print("2. Process webcam (live detection)")
    print("3. Process image file")

    try:
        choice = input("\nEnter your choice (1-3): ").strip()
    except:
        choice = "1"  # Default to video processing for non-interactive environments

    if choice == "2":
        # Webcam processing would need similar YOLOv8 updates
        print("\n📹 WEBCAM DETECTION - Feature needs YOLOv8 update")
        print("Please use video or image processing for now.")

    elif choice == "3":
        # Image processing
        image_path = input("Enter image path: ").strip(
        ) or "/content/test_image.jpg"
        print(f"\n🖼️  PROCESSING IMAGE: {image_path}")

        image_results = ocr_system.process_image(
            image_path=image_path,
            show_result=True
        )

        if image_results:
            print(
                f"\n📊 IMAGE SUMMARY: Processed {len(image_results)} detections")
        else:
            print("\n❌ No results from image processing")

    else:
        # Video processing (default)
        video_path = input("Enter video path (or press Enter for default): ").strip(
        ) or "/content/VID_20250805_112514.mp4"
        output_path = input("Enter output video path (or press Enter for default): ").strip(
        ) or "enhanced_output_with_annotations.mp4"

        print(f"\n🎬 PROCESSING VIDEO: {video_path}")
        video_results = ocr_system.process_video(
            video_path=video_path,
            output_video_path=output_path,
            frame_skip=2,  # Process more frames
            show_best_plates=True
        )

        if video_results:
            print(
                f"\n📊 VIDEO SUMMARY: Processed {len(video_results)} detections")
            print(f"📹 Annotated video saved as: {output_path}")
        else:
            print("\n❌ No results obtained from video processing")
