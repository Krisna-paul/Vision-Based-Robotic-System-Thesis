// esp32_robot.ino
// Upload this to your ESP32 using Arduino IDE
//
// LIBRARIES NEEDED (install via Arduino IDE Library Manager):
//   1. ArduinoJson by Benoit Blanchon  (version 7.x)
//   2. ESP32Servo by Kevin Harrington
//
// WIRING:
//   Servo Base      → GPIO 13
//   Servo Shoulder  → GPIO 12
//   Servo Elbow     → GPIO 14
//   Servo Wrist     → GPIO 27
//   Servo Roll      → GPIO 26
//   Servo Gripper   → GPIO 25
//
//   Motor Driver (L298N) — Left motors:
//     IN1 → GPIO 32, IN2 → GPIO 33, ENA → GPIO 15
//
//   Motor Driver (L298N) — Right motors:
//     IN3 → GPIO 18, IN4 → GPIO 19, ENB → GPIO 5
//
//   IMPORTANT: Power servos from 5V external supply (NOT ESP32 3.3V!)
//              Connect all GNDs together.

#include <Arduino.h>
#include <ArduinoJson.h>
#include <ESP32Servo.h>

// ── Servo pins ────────────────────────────────────────────────
#define PIN_BASE      13
#define PIN_SHOULDER  12
#define PIN_ELBOW     14
#define PIN_WRIST     27
#define PIN_ROLL      26
#define PIN_GRIPPER   25

// ── Motor pins ────────────────────────────────────────────────
// Left side
#define MOTOR_L_IN1   32
#define MOTOR_L_IN2   33
#define MOTOR_L_PWM   15

// Right side
#define MOTOR_R_IN1   18
#define MOTOR_R_IN2   19
#define MOTOR_R_PWM   5

#define MOTOR_SPEED   200   // 0–255 — adjust for your motors

// ── Servo objects ─────────────────────────────────────────────
Servo sBase, sShoulder, sElbow, sWrist, sRoll, sGripper;

// ── Home position angles ──────────────────────────────────────
const int HOME_BASE     = 90;
const int HOME_SHOULDER = 90;
const int HOME_ELBOW    = 90;
const int HOME_WRIST    = 90;
const int HOME_ROLL     = 90;
const int GRIPPER_OPEN  = 30;   // degrees — open
const int GRIPPER_CLOSE = 120;  // degrees — grip

// ── Current positions ─────────────────────────────────────────
int curBase = HOME_BASE;
int curShoulder = HOME_SHOULDER;
int curElbow = HOME_ELBOW;

// ════════════════════════════════════════════════════════════
void setup() {
  Serial.begin(115200);

  // Servos
  sBase.attach(PIN_BASE);
  sShoulder.attach(PIN_SHOULDER);
  sElbow.attach(PIN_ELBOW);
  sWrist.attach(PIN_WRIST);
  sRoll.attach(PIN_ROLL);
  sGripper.attach(PIN_GRIPPER);

  // Motors
  pinMode(MOTOR_L_IN1, OUTPUT); pinMode(MOTOR_L_IN2, OUTPUT);
  pinMode(MOTOR_R_IN1, OUTPUT); pinMode(MOTOR_R_IN2, OUTPUT);
  ledcSetup(0, 1000, 8);  ledcAttachPin(MOTOR_L_PWM, 0);
  ledcSetup(1, 1000, 8);  ledcAttachPin(MOTOR_R_PWM, 1);

  goHome();
  stopMotors();

  Serial.println("ACK:ready:OK");
}

// ════════════════════════════════════════════════════════════
void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    if (line.length() == 0) return;

    JsonDocument doc;
    DeserializationError err = deserializeJson(doc, line);
    if (err) {
      Serial.print("ACK:error:bad_json:");
      Serial.println(err.c_str());
      return;
    }

    processCommand(doc);
  }
}

// ── Command dispatcher ────────────────────────────────────────
void processCommand(JsonDocument& doc) {
  String cmd = doc["cmd"] | "stop";

  if (cmd == "stop") {
    stopMotors();
    Serial.println("ACK:stop:OK");

  } else if (cmd == "home") {
    goHome();
    Serial.println("ACK:home:OK");

  } else if (cmd == "move") {
    String dir      = doc["dir"]      | "forward";
    float  duration = doc["duration"] | 1.0;
    doMove(dir, (unsigned long)(duration * 1000));
    Serial.println("ACK:move:OK");

  } else if (cmd == "pick_object") {
    float nx    = doc["norm_x"] | 0.0;
    float ny    = doc["norm_y"] | 0.0;
    float depth = doc["depth"]  | 0.5;
    doPickObject(nx, ny, depth);
    Serial.println("ACK:pick_object:OK");

  } else if (cmd == "place_object") {
    float nx    = doc["norm_x"] | 0.0;
    float ny    = doc["norm_y"] | 0.0;
    float depth = doc["depth"]  | 0.5;
    doPlaceObject(nx, ny, depth);
    Serial.println("ACK:place_object:OK");

  } else {
    Serial.print("ACK:unknown:");
    Serial.println(cmd);
  }
}

// ── Motor control ─────────────────────────────────────────────
void motorLeft(int dir, int speed) {
  // dir: 1=forward, -1=backward, 0=stop
  if (dir > 0)       { digitalWrite(MOTOR_L_IN1, HIGH); digitalWrite(MOTOR_L_IN2, LOW); }
  else if (dir < 0)  { digitalWrite(MOTOR_L_IN1, LOW);  digitalWrite(MOTOR_L_IN2, HIGH); }
  else               { digitalWrite(MOTOR_L_IN1, LOW);  digitalWrite(MOTOR_L_IN2, LOW); }
  ledcWrite(0, speed);
}

void motorRight(int dir, int speed) {
  if (dir > 0)       { digitalWrite(MOTOR_R_IN1, HIGH); digitalWrite(MOTOR_R_IN2, LOW); }
  else if (dir < 0)  { digitalWrite(MOTOR_R_IN1, LOW);  digitalWrite(MOTOR_R_IN2, HIGH); }
  else               { digitalWrite(MOTOR_R_IN1, LOW);  digitalWrite(MOTOR_R_IN2, LOW); }
  ledcWrite(1, speed);
}

void stopMotors() {
  motorLeft(0, 0);
  motorRight(0, 0);
}

void doMove(String dir, unsigned long ms) {
  if      (dir == "forward")  { motorLeft(1,  MOTOR_SPEED); motorRight(1, MOTOR_SPEED); }
  else if (dir == "backward") { motorLeft(-1, MOTOR_SPEED); motorRight(-1, MOTOR_SPEED); }
  else if (dir == "left")     { motorLeft(-1, MOTOR_SPEED); motorRight(1, MOTOR_SPEED); }
  else if (dir == "right")    { motorLeft(1,  MOTOR_SPEED); motorRight(-1, MOTOR_SPEED); }
  delay(ms);
  stopMotors();
}

// ── Smooth servo move ─────────────────────────────────────────
void smoothServo(Servo& s, int from, int to, int stepDelay = 10) {
  int step = (to > from) ? 1 : -1;
  for (int pos = from; pos != to; pos += step) {
    s.write(pos);
    delay(stepDelay);
  }
  s.write(to);
}

// ── Arm control ───────────────────────────────────────────────
void openGripper()  { smoothServo(sGripper, sGripper.read(), GRIPPER_OPEN); }
void closeGripper() { smoothServo(sGripper, sGripper.read(), GRIPPER_CLOSE); }

void goHome() {
  smoothServo(sBase,     curBase,     HOME_BASE);
  smoothServo(sShoulder, curShoulder, HOME_SHOULDER);
  smoothServo(sElbow,    curElbow,    HOME_ELBOW);
  sWrist.write(HOME_WRIST);
  sRoll.write(HOME_ROLL);
  openGripper();
  curBase     = HOME_BASE;
  curShoulder = HOME_SHOULDER;
  curElbow    = HOME_ELBOW;
}

// ── Map normalized coords to servo angles ─────────────────────
// norm_x: -1(left) .. +1(right)  → base rotation
// norm_y: -1(top)  .. +1(bottom) → shoulder angle
// depth:   0(far)  ..  1(close)  → elbow extension

void doPickObject(float nx, float ny, float depth) {
  // Map to servo angles
  int baseAngle     = (int)map((long)(nx * 100),    -100, 100, 45, 135);
  int shoulderAngle = (int)map((long)(ny * 100),    -100, 100, 55, 115);
  int elbowAngle    = (int)map((long)(depth * 100),    0, 100, 120, 60);

  baseAngle     = constrain(baseAngle,     0, 180);
  shoulderAngle = constrain(shoulderAngle, 0, 180);
  elbowAngle    = constrain(elbowAngle,    0, 180);

  // 1. Open gripper
  openGripper();
  delay(300);

  // 2. Move base
  smoothServo(sBase, curBase, baseAngle);
  curBase = baseAngle;
  delay(200);

  // 3. Lower arm
  smoothServo(sShoulder, curShoulder, shoulderAngle);
  curShoulder = shoulderAngle;
  smoothServo(sElbow, curElbow, elbowAngle);
  curElbow = elbowAngle;
  sWrist.write(85);
  delay(400);

  // 4. Grip
  closeGripper();
  delay(400);

  // 5. Lift up
  smoothServo(sShoulder, curShoulder, 70);
  curShoulder = 70;
  smoothServo(sElbow, curElbow, 90);
  curElbow = 90;
}

void doPlaceObject(float nx, float ny, float depth) {
  int baseAngle     = (int)map((long)(nx * 100),    -100, 100, 45, 135);
  int shoulderAngle = (int)map((long)(ny * 100),    -100, 100, 55, 115);
  int elbowAngle    = (int)map((long)(depth * 100),    0, 100, 120, 60);

  baseAngle     = constrain(baseAngle,     0, 180);
  shoulderAngle = constrain(shoulderAngle, 0, 180);
  elbowAngle    = constrain(elbowAngle,    0, 180);

  // 1. Move base to target
  smoothServo(sBase, curBase, baseAngle);
  curBase = baseAngle;
  delay(200);

  // 2. Lower arm
  smoothServo(sShoulder, curShoulder, shoulderAngle);
  curShoulder = shoulderAngle;
  smoothServo(sElbow, curElbow, elbowAngle);
  curElbow = elbowAngle;
  sWrist.write(85);
  delay(400);

  // 3. Release
  openGripper();
  delay(400);

  // 4. Return home
  goHome();
}
