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
cap = cv2.VideoCapture(0)

# Set frame size to 800x600
FRAME_WIDTH = 800
FRAME_HEIGHT = 600

# ----- Output Video Writer -----
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('output.mp4', fourcc, cap.get(
    cv2.CAP_PROP_FPS) or 20.0, (FRAME_WIDTH, FRAME_HEIGHT))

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

    font = cv2.FONT_HERSHEY_DUPLEX
    font_scale = 1.2
    thickness = 2
    text = f"Crowd strength: {int(count)}"
    text_size, _ = cv2.getTextSize(text, font, font_scale, thickness)
    text_x = 20
    text_y = 50

    # Draw a filled rectangle as background for better readability
    cv2.rectangle(
        overlay,
        (text_x - 10, text_y - text_size[1] - 10),
        (text_x + text_size[0] + 10, text_y + 10),
        (0, 0, 0),  # Black background
        thickness=cv2.FILLED
    )

    cv2.putText(
        overlay,
        text,
        (text_x, text_y),
        font,
        font_scale,
        (255, 255, 255),
        thickness,
        cv2.LINE_AA
    )

    cv2.imshow("Crowd Detection", overlay)
    out.write(overlay)  # Write the frame to output video

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()  # Release the video writer
cv2.destroyAllWindows()
