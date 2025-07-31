import torch
import torchvision.transforms as transforms
import cv2
import numpy as np
from PIL import Image
import os
import time
from model import CSRNet

# ----- Load Model -----
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model = CSRNet()
checkpoint = torch.load("partBmodel_best.pth.tar",
                        map_location=device, weights_only=False)
model.load_state_dict(checkpoint['state_dict'])
model.to(device)
model.eval()

# ----- Image Transform -----
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])

# ----- Video Source -----
# Change to 0 for webcam
cap = cv2.VideoCapture(1)

# Set frame size to 800x600
FRAME_WIDTH = 800
FRAME_HEIGHT = 600

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Resize frame to 800x600
    frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))

    # Preprocess
    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(img)
    img_resized = img_pil.resize(
        (img_pil.width // 2, img_pil.height // 2))  # Resize for speed

    input_tensor = transform(img_resized).unsqueeze(0).to(device)

    # Inference
    with torch.no_grad():
        output = model(input_tensor).cpu().detach().numpy()[0][0]

    # Get count
    count = np.sum(output)

    # Visualize
    density_map = cv2.normalize(output, None, 0, 255, cv2.NORM_MINMAX)
    density_map = cv2.resize(density_map, (frame.shape[1], frame.shape[0]))
    density_map = cv2.applyColorMap(
        density_map.astype(np.uint8), cv2.COLORMAP_JET)

    overlay = cv2.addWeighted(frame, 0.6, density_map, 0.4, 0)

    cv2.putText(overlay, f"Estimated Count: {int(count)}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

    cv2.imshow("Crowd Detection", overlay)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
