/*
  Cresento | Motor A direction check
  New bench example, not the original test firmware.

  Recorded: Motor 1 ran both ways. The robot also drove under its own
  weight. Loaded RPM, current peaks and endurance remain unmeasured.
  Hardware: GM25-370CA 6 V gearmotor, TB6612FNG and ESP32.
  Requires Arduino-ESP32 3.x (Arduino.h, Serial, LEDC and GPIO).
  No external motor library. Original sketch dependencies are unknown.

  Verify PCB03 U4 wiring below before flashing. Early breadboard pins
  differ. Secure the chassis with both wheels clear, use a current-limited
  supply and keep a physical power disconnect within reach. Use a hardware
  pull-down on STBY. Open Serial Monitor at 115200 baud, no line ending.
  Send f or r once for a 400 ms pulse. Send s to stop early. Wait until
  the wheel stops before changing direction. Check actual wheel direction
  against the label. This unloaded check does not reproduce the load test.
*/
#include <Arduino.h>

constexpr int standbyPin = 4, pwmA = 25, a1 = 15, a2 = 33;
constexpr int pwmB = 13, b1 = 14, b2 = 2;
bool ready = false, running = false;
unsigned long started = 0;

void stopDrive() {
  digitalWrite(standbyPin, LOW);
  running = false;
  digitalWrite(a1, LOW);
  digitalWrite(a2, LOW);
}

void setup() {
  const int outputs[] = {standbyPin, pwmA, a1, a2, pwmB, b1, b2};
  for (int pin : outputs) {
    pinMode(pin, OUTPUT);
    digitalWrite(pin, LOW);
  }
  Serial.begin(115200);
  ready = ledcAttach(pwmA, 15000, 8) && ledcWrite(pwmA, 100);
  Serial.println(ready ? "Ready: f / r / s" : "PWM failed, drive disabled");
}

void loop() {
  if (running && millis() - started >= 400) stopDrive();
  if (!Serial.available()) return;
  int key = Serial.read();
  if (key == 's') {
    stopDrive();
    return;
  }
  if (!ready || running || (key != 'f' && key != 'r')) return;
  digitalWrite(a1, key == 'f');
  digitalWrite(a2, key == 'r');
  started = millis();
  running = true;
  digitalWrite(standbyPin, HIGH);
}
