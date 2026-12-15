# depth.py — MiDaS depth estimation (free, offline, runs on CPU)
# Downloads MiDaS_small automatically on first run (~80MB)

import cv2
import numpy as np
import torch
import torch.nn.functional as F


class DepthEstimator:
    """
    Uses Intel MiDaS (MiDaS_small) for monocular depth estimation.
    No calibration needed — returns relative depth (0=far, 1=close).
    
    Used to estimate how far an object is from the camera
    so the arm knows how far to extend.
    """

    def __init__(self):
        print("[Depth] Loading MiDaS_small model...")
        self._model = torch.hub.load(
            "intel-isl/MiDaS",
            "MiDaS_small",
            pretrained=True,
            trust_repo=True,
        )
        self._model.eval()

        transforms = torch.hub.load(
            "intel-isl/MiDaS",
            "transforms",
            trust_repo=True,
        )
        self._transform = transforms.small_transform
        print("[Depth] MiDaS ready.")

    def get_depth_map(self, frame: np.ndarray) -> np.ndarray:
        """
        Compute full depth map for a BGR frame.
        Returns normalized depth map (0..1), same size as input.
        0 = far, 1 = close.
        """
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        input_t = self._transform(img_rgb)

        with torch.no_grad():
            prediction = self._model(input_t)
            prediction = F.interpolate(
                prediction.unsqueeze(1),
                size=frame.shape[:2],
                mode="bicubic",
                align_corners=False,
            ).squeeze()

        depth_np = prediction.numpy()

        # Normalize: invert so 1=close, 0=far
        depth_norm = cv2.normalize(
            depth_np, None, 0, 1,
            cv2.NORM_MINMAX, cv2.CV_32F,
        )
        return depth_norm

    def get_object_depth(
        self,
        frame: np.ndarray,
        center: list[int],
        bbox: list[int] | None = None,
    ) -> float:
        """
        Get depth value at a specific point (or average over bbox region).
        Returns float 0..1  (1 = very close, 0 = very far).
        """
        depth_map = self.get_depth_map(frame)

        if bbox is not None:
            x1, y1, x2, y2 = bbox
            # Average depth in center 50% of bbox (avoid edges)
            px = int(0.25 * (x2 - x1))
            py = int(0.25 * (y2 - y1))
            roi = depth_map[y1+py:y2-py, x1+px:x2-px]
            if roi.size > 0:
                depth_value = float(np.median(roi))
                print(f"[Depth] BBox depth = {depth_value:.3f}")
                return depth_value

        cx, cy = center
        h, w   = depth_map.shape
        cy     = max(0, min(cy, h - 1))
        cx     = max(0, min(cx, w - 1))
        depth_value = float(depth_map[cy, cx])
        print(f"[Depth] Point depth at ({cx},{cy}) = {depth_value:.3f}")
        return depth_value

    def estimate_distance_category(self, depth_value: float) -> str:
        """Convert depth float to human-readable category."""
        if depth_value > 0.75:
            return "very_close"
        elif depth_value > 0.55:
            return "close"
        elif depth_value > 0.35:
            return "medium"
        else:
            return "far"

    def visualize(self, frame: np.ndarray) -> np.ndarray:
        """Return colorized depth map for debugging."""
        depth_map = self.get_depth_map(frame)
        depth_uint8 = (depth_map * 255).astype(np.uint8)
        return cv2.applyColorMap(depth_uint8, cv2.COLORMAP_MAGMA)


# ── Quick test ───────────────────────────────────────────────────
if __name__ == "__main__":
    import sys

    depth = DepthEstimator()

    if len(sys.argv) > 1:
        # Test on image file
        frame = cv2.imread(sys.argv[1])
        vis   = depth.visualize(frame)
        cv2.imshow("Depth Map", vis)
        cv2.waitKey(0)
    else:
        # Test on webcam
        cap = cv2.VideoCapture(0)
        print("Press Q to quit")
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            vis = depth.visualize(frame)
            combined = np.hstack([frame, vis])
            cv2.imshow("Original | Depth", combined)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        cap.release()
        cv2.destroyAllWindows()
