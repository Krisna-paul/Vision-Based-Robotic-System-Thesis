# color_utils.py — Color detection helper
# Used by vision.py to filter YOLO detections by color

import cv2
import numpy as np
from config import COLOR_RANGES


def detect_color_in_region(frame: np.ndarray, bbox: list[int]) -> str | None:
    """
    Given a frame and a bounding box [x1,y1,x2,y2],
    detect the dominant color of the object inside that box.
    Returns color name string or None.
    """
    x1, y1, x2, y2 = bbox
    # Add small padding to avoid background
    pad = 5
    x1 = max(0, x1 + pad)
    y1 = max(0, y1 + pad)
    x2 = min(frame.shape[1], x2 - pad)
    y2 = min(frame.shape[0], y2 - pad)

    if x2 <= x1 or y2 <= y1:
        return None

    roi = frame[y1:y2, x1:x2]
    if roi.size == 0:
        return None

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    best_color = None
    best_score = 0

    for color_name, ranges in COLOR_RANGES.items():
        lower1 = np.array(ranges[0])
        upper1 = np.array(ranges[1])
        mask = cv2.inRange(hsv, lower1, upper1)

        # Red wraps around in HSV — add second range
        if ranges[2] is not None:
            lower2 = np.array(ranges[2])
            upper2 = np.array(ranges[3])
            mask2  = cv2.inRange(hsv, lower2, upper2)
            mask   = cv2.bitwise_or(mask, mask2)

        score = int(mask.sum() / 255)   # number of matching pixels
        if score > best_score:
            best_score = score
            best_color = color_name

    # Only return if enough pixels match (at least 5% of region)
    min_pixels = int(roi.shape[0] * roi.shape[1] * 0.05)
    if best_score < min_pixels:
        return None

    return best_color


def color_matches(detected_color: str | None, target_color: str | None) -> bool:
    """Check if detected color matches requested color."""
    if target_color is None:
        return True    # no filter → accept all
    if detected_color is None:
        return False
    return detected_color.lower() == target_color.lower()


def draw_detection(
    frame: np.ndarray,
    bbox: list[int],
    label: str,
    color_name: str | None,
    confidence: float,
) -> np.ndarray:
    """Draw bounding box and label on frame."""
    x1, y1, x2, y2 = bbox

    # Pick display color
    box_color = {
        "red": (0, 0, 255), "green": (0, 255, 0), "blue": (255, 0, 0),
        "yellow": (0, 255, 255), "orange": (0, 165, 255),
    }.get(color_name or "", (200, 200, 200))

    cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)

    tag = f"{color_name or '?'} {label} {confidence:.2f}"
    cv2.putText(
        frame, tag,
        (x1, y1 - 8),
        cv2.FONT_HERSHEY_SIMPLEX, 0.55, box_color, 2,
    )
    return frame
