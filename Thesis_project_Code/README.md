# BengaliRoboNLP — Laptop + ESP32 Implementation

## Folder Structure
```
robot/
├── README.md
├── requirements.txt
├── config.py              ← all settings here
├── main.py                ← run this
├── asr.py                 ← speech to text (Vosk, free/offline)
├── nlu.py                 ← MuRIL intent + slot (your trained model)
├── vision.py              ← YOLOv8 + color filter
├── depth.py               ← MiDaS depth estimation
├── robot_control.py       ← sends commands to ESP32
├── color_utils.py         ← color detection helper
└── esp32/
    └── esp32_robot.ino    ← upload to ESP32
```

## Quick Start
1. Install: `pip install -r requirements.txt`
2. Copy your trained MuRIL model folder to `models/MuRIL/`
3. Copy your trained YOLOv8 weights to `models/yolov8_robot.pt`
4. Find ESP32 port: Windows=COM3, Linux=/dev/ttyUSB0, Mac=/dev/cu.usbserial
5. Run: `python main.py`
