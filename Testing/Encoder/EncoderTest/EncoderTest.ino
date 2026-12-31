// Cresento | Encoder only. Adapted from the December bench tests.
// EARLY BENCH WIRING ONLY. Disconnect motor power, keep encoder logic
// powered and turn the wheel by hand. Use 3.3 V logic at the ESP32.
// This sketch does not configure or drive any motor control pin.
#include <Arduino.h>
#define ENC1_A 36
#define ENC1_B 39
volatile long count = 0, countA = 0, countB = 0, errors = 0;
volatile int previousState = 0;
portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
unsigned long lastPrint = 0;

void IRAM_ATTR encoderISR() {
  portENTER_CRITICAL_ISR(&mux);
  int a = digitalRead(ENC1_A);
  int b = digitalRead(ENC1_B);
  int currentState = (a << 1) | b;
  int change = previousState ^ currentState;
  if (change & 2) countA++;
  if (change & 1) countB++;
  if (change == 1 || change == 2) {
    if ((previousState >> 1) ^ b) count++;
    else count--;
  } else if (change == 3) {
    errors++;
  }
  previousState = currentState;
  portEXIT_CRITICAL_ISR(&mux);
}

void setup() {
  Serial.begin(115200);
  pinMode(ENC1_A, INPUT);
  pinMode(ENC1_B, INPUT);
  previousState = (digitalRead(ENC1_A) << 1) | digitalRead(ENC1_B);
  attachInterrupt(digitalPinToInterrupt(ENC1_A), encoderISR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(ENC1_B), encoderISR, CHANGE);
  Serial.println("Turn wheel by hand | r resets counts");
}

void loop() {
  if (Serial.available() && Serial.read() == 'r') {
    portENTER_CRITICAL(&mux);
    count = countA = countB = errors = 0;
    previousState = (digitalRead(ENC1_A) << 1) | digitalRead(ENC1_B);
    portEXIT_CRITICAL(&mux);
    Serial.println("Encoder reset");
  }
  if (millis() - lastPrint >= 500) {
    lastPrint = millis();
    portENTER_CRITICAL(&mux);
    long c = count, a = countA, b = countB, e = errors;
    portEXIT_CRITICAL(&mux);
    Serial.printf("Count: %ld | A: %ld | B: %ld | Errors: %ld\n", c, a, b, e);
  }
}
