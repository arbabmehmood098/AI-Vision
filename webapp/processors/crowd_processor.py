import cv2
import torch
import torchvision.transforms as transforms
import numpy as np
from PIL import Image
import os
import sys

# Add crowd-monitoring to path
crowd_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'crowd-monitoring')
sys.path.append(crowd_dir)

try:
    from model import CSRNet
except ImportError:
    print("Warning: Could not import CSRNet model. Crowd monitoring may not work properly.")
    CSRNet = None

class CrowdProcessor:
    def __init__(self):
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                               std=[0.229, 0.224, 0.225]),
        ])
        self.load_model()
    
    def load_model(self):
        """Load the crowd counting model"""
        if CSRNet is None:
            print("CSRNet model not available")
            return
            
        try:
            model_path = os.path.join(os.path.dirname(__file__), '..', '..', 'crowd-monitoring', 'partBmodel_best.pth.tar')
            if not os.path.exists(model_path):
                print(f"Warning: Model file not found at {model_path}")
                return
            
            self.model = CSRNet()
            checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
            self.model.load_state_dict(checkpoint['state_dict'])
            self.model.to(self.device)
            self.model.eval()
            print("Crowd monitoring model loaded successfully")
        except Exception as e:
            print(f"Error loading crowd monitoring model: {e}")
            self.model = None
    
    def process_frame(self, frame):
        """Process a frame for crowd counting"""
        results = {
            'crowd_count': 0,
            'density_available': False
        }
        
        if self.model is None:
            # Return frame with error message
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, "Crowd Model Not Available", (15, 35), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            return frame, results
        
        try:
            # Preprocess frame
            img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img_rgb)
            
            # Resize for faster processing
            original_size = img_pil.size
            img_resized = img_pil.resize((img_pil.width // 2, img_pil.height // 2))
            
            input_tensor = self.transform(img_resized).unsqueeze(0).to(self.device)
            
            # Inference
            with torch.no_grad():
                output = self.model(input_tensor).cpu().detach().numpy()[0][0]
            
            # Get count
            count = int(np.sum(output))
            results['crowd_count'] = count
            results['density_available'] = True
            
            # Create density map visualization
            density_map = cv2.normalize(output, None, 0, 255, cv2.NORM_MINMAX)
            density_map = cv2.resize(density_map, (frame.shape[1], frame.shape[0]))
            density_map = cv2.applyColorMap(density_map.astype(np.uint8), cv2.COLORMAP_JET)
            
            # Overlay density map on original frame
            overlay = cv2.addWeighted(frame, 0.6, density_map, 0.4, 0)
            
            # Add count text
            text = f"Crowd Count: {count}"
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, 1.2, 2)[0]
            
            # Draw background rectangle
            cv2.rectangle(overlay, (10, 10), (text_size[0] + 30, text_size[1] + 30), 
                         (0, 0, 0), cv2.FILLED)
            cv2.putText(overlay, text, (20, text_size[1] + 20), 
                       cv2.FONT_HERSHEY_DUPLEX, 1.2, (255, 255, 255), 2, cv2.LINE_AA)
            
            return overlay, results
            
        except Exception as e:
            print(f"Error in crowd processing: {e}")
            # Return original frame with error
            cv2.rectangle(frame, (10, 10), (400, 50), (0, 0, 255), cv2.FILLED)
            cv2.putText(frame, f"Processing Error: {str(e)[:30]}", (15, 35), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            return frame, results