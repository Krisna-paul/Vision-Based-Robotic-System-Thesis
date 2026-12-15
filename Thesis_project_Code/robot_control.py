# robot_control.py — Sends commands to ESP32 via USB serial
# ESP32 controls: 6x servo (arm) + 4x DC motor (wheels)

import json
import time
import serial
import serial.tools.list_ports
from config import ESP32_PORT, ESP32_BAUD


def list_serial_ports():
    """Helper: print all available serial ports."""
    ports = serial.tools.list_ports.comports()
    print("\n[Serial] Available ports:")
    for p in ports:
        print(f"  {p.device}  —  {p.description}")
    print()


class RobotController:
    """
    Sends structured JSON commands to ESP32.
    ESP32 decodes and controls motors + servos.

    Command format (JSON over serial):
    {
        "cmd": "pick_object" | "pick_and_place" | "place_object"
               | "move" | "stop",
        "norm_x":  float  -1..+1  (horizontal position from center)
        "norm_y":  float  -1..+1  (vertical position from center)
        "depth":   float  0..1    (1=close, 0=far)
        "dir":     "forward"|"backward"|"left"|"right"
        "duration": float         (seconds for move command)
    }

    Response from ESP32:
    "ACK:<cmd>:<status>"
    """

    TIMEOUT_ACK = 10.0   # seconds to wait for ESP32 response

    def __init__(self):
        self._ser = None
        self._connect()

    def _connect(self):
        try:
            self._ser = serial.Serial(
                ESP32_PORT, ESP32_BAUD,
                timeout=self.TIMEOUT_ACK,
            )
            time.sleep(2.0)   # ESP32 resets on serial connect
            # Flush startup messages
            self._ser.reset_input_buffer()
            print(f"[Robot] Connected to ESP32 on {ESP32_PORT}")
        except serial.SerialException as e:
            print(f"\n[Robot] ERROR: Cannot open {ESP32_PORT}")
            print("  Try these steps:")
            print("  1. Check USB cable is connected")
            print("  2. Run list_serial_ports() to see available ports")
            print("  3. Update ESP32_PORT in config.py")
            print(f"  Details: {e}\n")
            self._ser = None

    def is_connected(self) -> bool:
        return self._ser is not None and self._ser.is_open

    def _send(self, payload: dict) -> str | None:
        """Send JSON command and wait for ACK."""
        if not self.is_connected():
            print("[Robot] Not connected to ESP32")
            return None

        cmd_str = json.dumps(payload) + "\n"
        self._ser.write(cmd_str.encode())
        print(f"[Robot] TX: {cmd_str.strip()}")

        # Wait for ACK
        try:
            line = self._ser.readline().decode().strip()
            print(f"[Robot] RX: {line}")
            return line
        except Exception as e:
            print(f"[Robot] No ACK: {e}")
            return None

    # ── High-level commands ───────────────────────────────────────

    def pick_object(
        self,
        norm_x: float = 0.0,
        norm_y: float = 0.0,
        depth:  float = 0.5,
    ) -> bool:
        """
        Move arm to object position and pick it up.
        norm_x, norm_y: -1..+1 from frame center
        depth: 0(far)..1(close)
        """
        resp = self._send({
            "cmd":    "pick_object",
            "norm_x": round(norm_x, 3),
            "norm_y": round(norm_y, 3),
            "depth":  round(depth, 3),
        })
        return resp is not None and "OK" in resp

    def place_object(
        self,
        norm_x: float = 0.0,
        norm_y: float = 0.0,
        depth:  float = 0.5,
    ) -> bool:
        """Move arm to target and release gripper."""
        resp = self._send({
            "cmd":    "place_object",
            "norm_x": round(norm_x, 3),
            "norm_y": round(norm_y, 3),
            "depth":  round(depth, 3),
        })
        return resp is not None and "OK" in resp

    def move(
        self,
        direction: str,
        duration:  float = 1.0,
    ) -> bool:
        """Move car in direction for duration seconds."""
        if direction not in ("forward", "backward", "left", "right"):
            print(f"[Robot] Invalid direction: {direction}")
            return False
        resp = self._send({
            "cmd":      "move",
            "dir":      direction,
            "duration": round(duration, 2),
        })
        return resp is not None and "OK" in resp

    def stop(self) -> bool:
        """Emergency stop — halt all motors."""
        resp = self._send({"cmd": "stop"})
        return resp is not None

    def home(self) -> bool:
        """Return arm to home position."""
        resp = self._send({"cmd": "home"})
        return resp is not None

    def release(self):
        if self._ser and self._ser.is_open:
            self.stop()
            self._ser.close()
            print("[Robot] Serial closed.")


# ── Quick test ───────────────────────────────────────────────────
if __name__ == "__main__":
    list_serial_ports()
    robot = RobotController()

    if robot.is_connected():
        print("Testing movement...")
        robot.move("forward", 1.0)
        time.sleep(0.5)
        robot.move("backward", 1.0)
        time.sleep(0.5)
        robot.home()
        robot.release()
