// Cresento | Motor only. Adapted from the 12 December bench test.
// EARLY BENCH WIRING ONLY. Do not use this pin map on PCB03.
// Secure the chassis, wheels clear. Use only channel A and isolate motor B.
// GPIO25 was called BIN1 in the test code. It connects to AIN2 on the driver.
#include <Arduino.h>
constexpr int PWMA = 14, AIN1 = 33, AIN2 = 25, STBY = 23;
constexpr unsigned long RUN_TIME = 3000;
int pwm = 128;
bool running = false;
unsigned long startTime = 0;

void stopMotor() {
  digitalWrite(STBY, LOW);
  analogWrite(PWMA, 0);
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, LOW);
  running = false;
  Serial.println("MOTOR STOPPED");
}

void startMotor(bool forward) {
  if (running || pwm == 0) return;
  digitalWrite(AIN1, forward ? HIGH : LOW);
  digitalWrite(AIN2, forward ? LOW : HIGH);
  analogWrite(PWMA, pwm);
  digitalWrite(STBY, HIGH);
  startTime = millis();
  running = true;
  Serial.println(forward ? "FORWARD" : "REVERSE");
}

void setup() {
  Serial.begin(115200);
  pinMode(STBY, OUTPUT);
  digitalWrite(STBY, LOW);
  pinMode(PWMA, OUTPUT);
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  stopMotor();
  Serial.println("f forward | b reverse | s stop | +/- PWM while stopped");
  Serial.printf("PWM: %d/255\n", pwm);
}

void loop() {
  if (running && millis() - startTime >= RUN_TIME) stopMotor();
  if (!Serial.available()) return;
  char cmd = Serial.read();
  switch (cmd) {
    case 'f': startMotor(true); break;
    case 'b': startMotor(false); break;
    case 's': stopMotor(); break;
    case '+':
    case '-':
      if (!running) {
        pwm += (cmd == '+') ? 25 : -25;
        if (pwm > 255) pwm = 255;
        if (pwm < 0) pwm = 0;
        Serial.printf("PWM: %d/255\n", pwm);
      }
      break;
  }
}
