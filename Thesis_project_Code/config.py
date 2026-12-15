# config.py — All settings in one place
import os

# ── PATHS ────────────────────────────────────────────────────────
# Put your trained MuRIL model folder here (from Google Drive)
MURIL_MODEL_PATH  = "models/MuRIL"

# Put your trained YOLOv8 weights here
YOLO_MODEL_PATH   = "models/yolov8_robot.pt"

# Vosk speech model (free offline ASR — downloaded automatically)
VOSK_MODEL_PATH   = "models/vosk-model-small-bn-0.9"  # Bengali
VOSK_MODEL_EN     = "models/vosk-model-small-en-us-0.15"  # English fallback

# ── ESP32 ────────────────────────────────────────────────────────
# Windows: "COM3" or "COM4" etc.
# Linux:   "/dev/ttyUSB0" or "/dev/ttyACM0"
# Mac:     "/dev/cu.usbserial-xxxx"
ESP32_PORT  = "COM3"        # ← CHANGE THIS to your port
ESP32_BAUD  = 115200

# ── CAMERA ───────────────────────────────────────────────────────
CAMERA_INDEX   = 0          # 0 = built-in webcam, 1 = USB cam
CAMERA_WIDTH   = 640
CAMERA_HEIGHT  = 480

# ── MICROPHONE ───────────────────────────────────────────────────
# Leave as None to use default laptop mic
MIC_DEVICE_INDEX = None

# ── NLU ──────────────────────────────────────────────────────────
INTENT_LABELS = [
    "move_robot",
    "pick_and_place",
    "pick_object",
    "place_object",
    "stop"
]

# Label map file (created during training)
LABEL_MAP_PATH = "models/MuRIL/label_map.json"

# ── VISION ───────────────────────────────────────────────────────
DETECTION_CONFIDENCE = 0.50   # minimum confidence to count detection
DETECTION_IOU        = 0.45

# Your 8 object classes (must match Roboflow training order)
OBJECT_CLASSES = [
    "ball",
    "box",
    "circle_cube",
    "container",
    "plus_cube",
    "pyramid_cube",
    "square_cube",
    "star_cube"
]

# ── COLOR HSV RANGES ─────────────────────────────────────────────
# Format: (lower1, upper1, lower2, upper2)  — lower2/upper2 only for red
COLOR_RANGES = {
    "red":    ([0, 120, 70],   [10, 255, 255], [170, 120, 70], [180, 255, 255]),
    "green":  ([36, 50, 50],   [86, 255, 255], None, None),
    "blue":   ([100, 150, 50], [130, 255, 255], None, None),
    "yellow": ([20, 100, 100], [30, 255, 255],  None, None),
    "orange": ([10, 100, 100], [20, 255, 255],  None, None),
    "white":  ([0, 0, 180],    [180, 30, 255],  None, None),
    "black":  ([0, 0, 0],      [180, 255, 50],  None, None),
    "purple": ([130, 50, 50],  [160, 255, 255], None, None),
}

# Bengali color words → English
BENGALI_COLORS = {
    "লাল": "red",    "সবুজ": "green",  "নীল": "blue",
    "হলুদ": "yellow", "কমলা": "orange", "সাদা": "white",
    "কালো": "black",  "বেগুনি": "purple",
    # Romanized Bengali
    "lal": "red",    "sobuj": "green", "nil": "blue",
    "holud": "yellow","komla": "orange","sada": "white",
    "kalo": "black",  "beguni": "purple",
}

# ── ROBOT MOVEMENT ───────────────────────────────────────────────
MOVE_DURATION_DEFAULT = 1.0   # seconds
