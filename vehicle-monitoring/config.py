# Vehicle Counter Configuration

# Video settings
VIDEO_PATH = "your-input-video.mp4"  # Change this to your video file
MODEL_PATH = "vehicle-detection-v3.pt"

# Display settings
MAX_DISPLAY_WIDTH = 1280   # Maximum width of display window
MAX_DISPLAY_HEIGHT = 720   # Maximum height of display window

# Counting box coordinates (x1, y1, x2, y2) - vehicles are counted when their center is inside this box
# Adjust these coordinates based on your video to create a counting zone
COUNTING_BOX = [10, 500, 2000, 1000]  # [x1, y1, x2, y2] - adjust these values

# Line settings (kept for backward compatibility, but not used for counting)
LINE_Y = 400  # Y-position of counting line (adjust based on your video)
LINE_THICKNESS = 2

# Distance threshold for accurate classification (pixels from bottom)
# Vehicles closer to camera (higher y values) are more accurately classified
DISTANCE_THRESHOLD = 100  # Only count vehicles within this distance from bottom

# Confidence thresholds
CONFIDENCE_THRESHOLD = 0.15  # Minimum confidence for initial detection
# Minimum confidence required for classification correction
CORRECTION_CONFIDENCE_THRESHOLD = 0.15

# Tracking settings
MAX_AGE = 30  # Maximum age of tracks before they are deleted

# Vehicle classes and their colors (BGR format)
VALID_CLASSES = ['bike', 'car', 'htv', 'rickshaw']
CLASS_COLORS = {
    'bike': (0, 255, 0),      # Green
    'car': (255, 0, 0),       # Blue
    'htv': (0, 0, 255),       # Red
    'rickshaw': (255, 255, 0)  # Cyan
}

# Display settings
# Show the distance threshold line for debugging
SHOW_DISTANCE_THRESHOLD_LINE = True
SHOW_TRACK_IDS = True  # Show track IDs on bounding boxes
