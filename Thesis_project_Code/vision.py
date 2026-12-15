# vision.py — YOLOv8 object detection + color filtering
# Uses your trained YOLOv8 model (no API, runs offline)

import cv2
import numpy as np
from ultralytics import YOLO

from config import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT,
    YOLO_MODEL_PATH, DETECTION_CONFIDENCE, DETECTION_IOU,
)
from color_utils import detect_color_in_region, color_matches, draw_detection


class VisionSystem:
    """
    Handles:
    - Camera capture
    - YOLOv8 object detection
    - Color-based filtering (find 'red ball', 'green container' etc.)
    - Returns pixel center + normalized coords for robot control
    """

    def __init__(self):
        print(f"[Vision] Loading YOLOv8 from {YOLO_MODEL_PATH}...")
        self._yolo = YOLO(YOLO_MODEL_PATH)

        print(f"[Vision] Opening camera {CAMERA_INDEX}...")
        self._cap = cv2.VideoCapture(CAMERA_INDEX)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAMERA_WIDTH)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

        if not self._cap.isOpened():
            raise RuntimeError(
                f"[Vision] Cannot open camera {CAMERA_INDEX}. "
                "Try CAMERA_INDEX=1 in config.py"
            )
        print("[Vision] Camera ready.")

    # ── Public API ────────────────────────────────────────────────

    def get_frame(self) -> np.ndarray | None:
        """Capture one frame from camera."""
        ret, frame = self._cap.read()
        return frame if ret else None

    def detect(
        self,
        object_color: str | None = None,
        object_class: str | None = None,
    ) -> dict | None:
        """
        Run detection and return best matching object.

        Args:
            object_color: e.g. "red", "green" — filters by color
            object_class: e.g. "ball", "box" — filters by class name

        Returns dict with keys:
            label, color, confidence,
            bbox [x1,y1,x2,y2],
            center [cx, cy],
            norm_x, norm_y    ← -1..+1 from frame center
            area
        or None if nothing found.
        """
        frame = self.get_frame()
        if frame is None:
            return None

        results = self._yolo(
            frame,
            conf=DETECTION_CONFIDENCE,
            iou=DETECTION_IOU,
            verbose=False,
        )

        candidates = []

        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf  = float(box.conf[0])
                cls   = int(box.cls[0])
                label = self._yolo.names[cls]

                # Class filter
                if object_class and object_class.lower() not in label.lower():
                    continue

                # Color detection inside bounding box
                detected_color = detect_color_in_region(frame, [x1, y1, x2, y2])

                # Color filter
                if not color_matches(detected_color, object_color):
                    continue

                cx   = (x1 + x2) // 2
                cy   = (y1 + y2) // 2
                area = (x2 - x1) * (y2 - y1)

                # Normalized coords (-1..+1) from frame center
                fw, fh   = frame.shape[1], frame.shape[0]
                norm_x   = round((cx / fw) * 2 - 1, 3)
                norm_y   = round((cy / fh) * 2 - 1, 3)

                candidates.append({
                    "label":      label,
                    "color":      detected_color,
                    "confidence": conf,
                    "bbox":       [x1, y1, x2, y2],
                    "center":     [cx, cy],
                    "norm_x":     norm_x,
                    "norm_y":     norm_y,
                    "area":       area,
                    "frame":      frame,
                })

        if not candidates:
            print(f"[Vision] No object found "
                  f"(color={object_color}, class={object_class})")
            return None

        # Return largest (closest) matching object
        best = max(candidates, key=lambda d: d["area"])
        print(f"[Vision] Found: {best['color']} {best['label']} "
              f"at center=({best['center'][0]},{best['center'][1]}) "
              f"conf={best['confidence']:.2f}")
        return best

    def show_live(self, window_name: str = "Robot View"):
        """Show live camera feed with detections. Press Q to quit."""
        print("[Vision] Live view — press Q to quit")
        while True:
            frame = self.get_frame()
            if frame is None:
                break

            results = self._yolo(frame, conf=DETECTION_CONFIDENCE, verbose=False)
            annotated = results[0].plot()
            cv2.imshow(window_name, annotated)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cv2.destroyAllWindows()

    def release(self):
        self._cap.release()
        cv2.destroyAllWindows()


# ── Quick test ───────────────────────────────────────────────────
if __name__ == "__main__":
    cam = VisionSystem()

    print("Testing detection — show a colored object to the camera")
    for color in ["red", "green", "blue"]:
        print(f"\nLooking for {color} object...")
        result = cam.detect(object_color=color)
        if result:
            print(f"  → Found {result['color']} {result['label']} "
                  f"at {result['center']}")
        else:
            print(f"  → Not found")

    cam.release()
