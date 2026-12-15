# main.py — BengaliRoboNLP Master Controller
# Runs on laptop. Connects to ESP32 via USB.
# Free, offline, no API keys needed.
#
# Pipeline:
#   Laptop mic → Vosk ASR → MuRIL NLU → YOLOv8+MiDaS → ESP32 → Robot

import time
import sys
import threading
import cv2

from config import MOVE_DURATION_DEFAULT
from asr           import BilingualASR, MIC_DEVICE_INDEX
from nlu           import MuRILNLU
from vision        import VisionSystem
from depth         import DepthEstimator
from robot_control import RobotController, list_serial_ports


# ── WAKE WORD ─────────────────────────────────────────────────────
# Say this word before each command
WAKE_WORD = "robot"


class BengaliRoboSystem:

    def __init__(self):
        print("\n" + "="*55)
        print("  BengaliRoboNLP — Bilingual Robot Control System")
        print("="*55 + "\n")

        print("Loading subsystems...\n")

        # Load all modules
        self.asr    = BilingualASR(mic_device=MIC_DEVICE_INDEX)
        self.nlu    = MuRILNLU()
        self.vision = VisionSystem()
        self.depth  = DepthEstimator()
        self.robot  = RobotController()

        self._running    = False
        self._nav_active = False   # True while navigating to object

        print("\n" + "="*55)
        print("  System Ready!")
        print(f"  Say '{WAKE_WORD}' to activate, then give your command.")
        print("  Press Ctrl+C to quit.")
        print("="*55 + "\n")

    # ── Main loop ─────────────────────────────────────────────────

    def run(self):
        self._running = True
        try:
            while self._running:
                self._listen_and_execute()
        except KeyboardInterrupt:
            print("\n[Main] Shutting down...")
        finally:
            self.shutdown()

    def _listen_and_execute(self):
        """One full listen + parse + execute cycle."""

        # Step 1 — Wait for wake word
        text = self.asr.listen(timeout=10)
        if not text:
            return

        if WAKE_WORD not in text.lower():
            # No wake word — ignore silently
            return

        print(f"\n[Main] Wake word heard! Listening for command...")

        # Step 2 — Listen for actual command
        command_text = self.asr.listen(timeout=8)
        if not command_text:
            print("[Main] No command heard.")
            return

        # Step 3 — Parse intent + slots
        nlu_result = self.nlu.parse(command_text)
        intent     = nlu_result["intent"]

        print(f"\n[Main] Intent: {intent} "
              f"(conf={nlu_result['confidence']:.2f})")

        # Step 4 — Execute
        self._execute(nlu_result)

    # ── Execution dispatcher ──────────────────────────────────────

    def _execute(self, nlu: dict):
        intent = nlu["intent"]

        if intent == "stop":
            self._do_stop()

        elif intent == "move_robot":
            self._do_move(nlu)

        elif intent == "pick_object":
            self._do_pick(nlu["object_color"])

        elif intent == "place_object":
            self._do_place(nlu["target_color"])

        elif intent == "pick_and_place":
            self._do_pick_and_place(
                nlu["object_color"],
                nlu["target_color"],
                nlu.get("direction"),
            )

        else:
            print(f"[Main] Unknown intent: {intent}")

    # ── Action implementations ────────────────────────────────────

    def _do_stop(self):
        print("[Main] STOP")
        self._nav_active = False
        self.robot.stop()

    def _do_move(self, nlu: dict):
        direction = nlu.get("direction")
        duration  = nlu.get("duration") or MOVE_DURATION_DEFAULT

        if not direction:
            print("[Main] Move command — no direction detected")
            return

        print(f"[Main] Moving {direction} for {duration}s")
        self.robot.move(direction, duration)

    def _do_pick(self, object_color: str | None) -> bool:
        """Navigate to object, pick it up."""
        print(f"[Main] Pick: looking for {object_color or 'any'} object...")

        position = self._navigate_to_object(object_color)
        if position is None:
            print("[Main] Could not find object.")
            return False

        success = self.robot.pick_object(
            norm_x=position["norm_x"],
            norm_y=position["norm_y"],
            depth =position["depth"],
        )
        if success:
            print("[Main] Object picked!")
        return success

    def _do_place(self, target_color: str | None) -> bool:
        """Navigate to target container, place object."""
        print(f"[Main] Place: looking for {target_color or 'any'} container...")

        position = self._navigate_to_object(target_color)
        if position is None:
            print("[Main] Could not find target container.")
            return False

        success = self.robot.place_object(
            norm_x=position["norm_x"],
            norm_y=position["norm_y"],
            depth =position["depth"],
        )
        if success:
            print("[Main] Object placed!")
        return success

    def _do_pick_and_place(
        self,
        object_color: str | None,
        target_color: str | None,
        direction:    str | None,
    ):
        """Full pick-and-place sequence."""
        print(f"[Main] Pick-and-place: "
              f"{object_color} → {target_color} "
              f"(nav_dir={direction})")

        # Step 1: Pick object
        picked = self._do_pick(object_color)
        if not picked:
            print("[Main] Pick failed — aborting.")
            return

        time.sleep(0.5)

        # Step 2: Navigate to target (if direction specified)
        if direction:
            print(f"[Main] Navigating {direction} to target...")
            self.robot.move(direction, MOVE_DURATION_DEFAULT)
            time.sleep(0.3)

        # Step 3: Place in target
        placed = self._do_place(target_color)
        if placed:
            print("[Main] Pick-and-place complete!")
        else:
            print("[Main] Place failed.")

    # ── Navigation helper ─────────────────────────────────────────

    def _navigate_to_object(
        self,
        color: str | None,
        max_attempts: int = 30,
    ) -> dict | None:
        """
        Actively navigate car toward object until it's close and centered.
        Returns position dict with norm_x, norm_y, depth — or None.
        """
        self._nav_active = True
        frame = self.vision.get_frame()

        for attempt in range(max_attempts):
            if not self._nav_active:
                return None

            detection = self.vision.detect(object_color=color)

            if detection is None:
                # Can't see it — rotate to search
                print(f"[Nav] Attempt {attempt+1}: not visible, rotating...")
                self.robot.move("right", 0.3)
                time.sleep(0.2)
                continue

            nx   = detection["norm_x"]
            ny   = detection["norm_y"]
            bbox = detection["bbox"]

            # Get depth
            depth = self.depth.get_object_depth(
                detection["frame"],
                detection["center"],
                bbox,
            )
            dist_cat = self.depth.estimate_distance_category(depth)

            print(f"[Nav] Attempt {attempt+1}: "
                  f"nx={nx:.2f} ny={ny:.2f} "
                  f"depth={depth:.2f} ({dist_cat})")

            # Close enough and centered → done
            if dist_cat in ("very_close", "close") and abs(nx) < 0.15:
                print("[Nav] Object in range!")
                self._nav_active = False
                return {
                    "norm_x": nx,
                    "norm_y": ny,
                    "depth":  depth,
                }

            # Center horizontally
            if nx > 0.15:
                self.robot.move("right", 0.2)
            elif nx < -0.15:
                self.robot.move("left", 0.2)
            else:
                # Centered — move closer
                self.robot.move("forward", 0.25)

            time.sleep(0.15)

        print("[Nav] Max attempts reached — object not reachable")
        self._nav_active = False
        return None

    # ── Shutdown ──────────────────────────────────────────────────

    def shutdown(self):
        self._running = False
        self.robot.stop()
        self.robot.home()
        self.robot.release()
        self.vision.release()
        print("[Main] Goodbye.")


# ── Entry point ───────────────────────────────────────────────────
if __name__ == "__main__":
    # Show available serial ports before starting
    list_serial_ports()

    system = BengaliRoboSystem()
    system.run()
