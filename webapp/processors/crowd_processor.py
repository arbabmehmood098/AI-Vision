import cv2
import torch
import torchvision.transforms as transforms
import numpy as np
from PIL import Image
import os
import sys
from ultralytics import YOLO

# Add crowd-monitoring to path
crowd_dir = os.path.join(os.path.dirname(
    __file__), '..', '..', 'crowd-monitoring')
sys.path.append(crowd_dir)

try:
    from model import CSRNet
except ImportError:
    print("Warning: Could not import CSRNet model. High density crowd monitoring may not work properly.")
    CSRNet = None


class CrowdProcessor:
    def __init__(self):
        self.csrnet_model = None
        self.yolo_model = None
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu")
        self.transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225]),
        ])
        self.current_mode = "high_density"  # Default mode
        self.load_models()

    def load_models(self):
        """Load both crowd counting models"""
        # Load CSRNet for high density
        if CSRNet is not None:
            try:
                model_path = os.path.join(os.path.dirname(
                    __file__), '..', '..', 'crowd-monitoring', 'partBmodel_best.pth.tar')
                if os.path.exists(model_path):
                    self.csrnet_model = CSRNet()
                    checkpoint = torch.load(
                        model_path, map_location=self.device, weights_only=False)
                    self.csrnet_model.load_state_dict(checkpoint['state_dict'])
                    self.csrnet_model.to(self.device)
                    self.csrnet_model.eval()
                    print(
                        "High density crowd monitoring model (CSRNet) loaded successfully")
                else:
                    print(
                        f"Warning: CSRNet model file not found at {model_path}")
            except Exception as e:
                print(f"Error loading CSRNet model: {e}")
                self.csrnet_model = None

        # Load YOLO for low density
        try:
            yolo_path = os.path.join(os.path.dirname(
                __file__), '..', '..', 'face-dataset-generator', 'yolov8n.pt')
            if os.path.exists(yolo_path):
                self.yolo_model = YOLO(yolo_path)
                print("Low density crowd monitoring model (YOLO) loaded successfully")
            else:
                print(f"Warning: YOLO model file not found at {yolo_path}")
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            self.yolo_model = None

    def set_mode(self, mode):
        """Set the crowd counting mode"""
        if mode in ["low_density", "high_density"]:
            self.current_mode = mode
            return True
        return False

    def process_frame(self, frame):
        """Process a frame for crowd counting based on current mode"""
        results = {
            'crowd_count': 0,
            'mode': self.current_mode,
            'density_available': False
        }

        if self.current_mode == "low_density":
            return self._process_low_density(frame, results)
        else:
            return self._process_high_density(frame, results)

    def _process_low_density(self, frame, results):
        """Process frame using YOLO for person detection (low density)"""
        if self.yolo_model is None:
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, "YOLO Model Not Available", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            return frame, results

        try:
            # Run YOLO detection
            results_yolo = self.yolo_model(frame, verbose=False)

            person_count = 0
            for result in results_yolo:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Class 0 is person in COCO dataset
                        if box.cls == 0:  # Person class
                            person_count += 1
                            # Draw bounding box
                            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                            conf = box.conf[0].cpu().numpy()
                            cv2.rectangle(frame, (int(x1), int(y1)),
                                          (int(x2), int(y2)), (0, 255, 0), 2)
                            cv2.putText(frame, f"Person {conf:.2f}", (int(x1), int(y1) - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            results['crowd_count'] = person_count
            results['density_available'] = True

            # Add count text
            text = f"Person Count: {person_count}"
            text_size = cv2.getTextSize(
                text, cv2.FONT_HERSHEY_DUPLEX, 1.0, 2)[0]

            # Draw background rectangle
            cv2.rectangle(frame, (10, 10), (text_size[0] + 30, text_size[1] + 30),
                          (0, 0, 0), cv2.FILLED)
            cv2.putText(frame, text, (20, text_size[1] + 20),
                        cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)

            return frame, results

        except Exception as e:
            print(f"Error in low density processing: {e}")
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, f"Processing Error: {str(e)[:30]}", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            return frame, results

    def _process_high_density(self, frame, results):
        """Process frame using CSRNet for crowd counting (high density)"""
        if self.csrnet_model is None:
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, "CSRNet Model Not Available", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            return frame, results

        try:
            # Preprocess frame
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img_rgb)

            # Resize for faster processing
            original_size = img_pil.size
            img_resized = img_pil.resize(
                (img_pil.width // 2, img_pil.height // 2))

            input_tensor = self.transform(
                img_resized).unsqueeze(0).to(self.device)

            # Inference
            with torch.no_grad():
                output = self.csrnet_model(
                    input_tensor).cpu().detach().numpy()[0][0]

            # Get count
            count = int(np.sum(output))
            results['crowd_count'] = count
            results['density_available'] = True

            # Create density map visualization
            density_map = cv2.normalize(output, None, 0, 255, cv2.NORM_MINMAX)
            density_map = cv2.resize(
                density_map, (frame.shape[1], frame.shape[0]))
            density_map = cv2.applyColorMap(
                density_map.astype(np.uint8), cv2.COLORMAP_JET)

            # Overlay density map on original frame
            overlay = cv2.addWeighted(frame, 0.6, density_map, 0.4, 0)

            # Add count text
            text = f"Crowd Count: {count}"
            text_size = cv2.getTextSize(
                text, cv2.FONT_HERSHEY_DUPLEX, 1.0, 2)[0]

            # Draw background rectangle
            cv2.rectangle(overlay, (10, 10), (text_size[0] + 30, text_size[1] + 30),
                          (0, 0, 0), cv2.FILLED)
            cv2.putText(overlay, text, (20, text_size[1] + 20),
                        cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)

            return overlay, results

        except Exception as e:
            print(f"Error in high density processing: {e}")
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, f"Processing Error: {str(e)[:30]}", (15, 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            return frame, results
