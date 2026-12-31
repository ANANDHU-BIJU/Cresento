// Reference | Combined 13 December sketch reassembled from chat excerpts.
// EARLY BENCH WIRING ONLY. Not PCB03. GPIO25 named BIN1 here goes to AIN2.
// Secure the chassis, raise the wheels and isolate motor B.
// 234/255 is a duty setting. Actual motor voltage was not verified.
#include <Arduino.h>
#define PWMA 14
#define AIN1 33
#define BIN1 25
#define STBY 23
#define ENC1_A 36
#define ENC1_B 39
#define MOTOR_PWM 234
#define RUN_TIME 10000
volatile long count = 0;
volatile long countA = 0;
volatile long countB = 0;
volatile long errors = 0;
volatile int previousState = 0;
portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
bool running = false;
unsigned long startTime = 0;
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

void stopMotor() {
  digitalWrite(STBY, LOW);
  analogWrite(PWMA, 0);
  digitalWrite(AIN1, LOW);
  digitalWrite(BIN1, LOW);
  running = false;
  Serial.println("MOTOR STOPPED");
}

void startMotor() {
  if (running) return;
  digitalWrite(AIN1, HIGH);
  digitalWrite(BIN1, LOW);
  digitalWrite(STBY, HIGH);
  analogWrite(PWMA, MOTOR_PWM);
  startTime = millis();
  running = true;
  Serial.println("MOTOR STARTED");
  Serial.println("PWM = 234 / 255");
  Serial.println("Duration = 10 seconds");
}

void setup() {
  Serial.begin(115200);
  pinMode(PWMA, OUTPUT);
  pinMode(AIN1, OUTPUT);
  pinMode(BIN1, OUTPUT);
  pinMode(STBY, OUTPUT);
  pinMode(ENC1_A, INPUT);
  pinMode(ENC1_B, INPUT);
  previousState = (digitalRead(ENC1_A) << 1) | digitalRead(ENC1_B);
  attachInterrupt(digitalPinToInterrupt(ENC1_A), encoderISR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(ENC1_B), encoderISR, CHANGE);
  stopMotor();
  Serial.println("\nMOTOR 1 TEST READY");
  Serial.println("Send 'f' to run for 10 seconds");
  Serial.println("Send 's' to stop manually");
  Serial.println("Send 'r' to reset encoder");
}

void loop() {
  if (Serial.available()) {
    char cmd = Serial.read();
    if (cmd == 'f') {
      startMotor();
    } else if (cmd == 's') {
      stopMotor();
    } else if (cmd == 'r' && !running) {
      portENTER_CRITICAL(&mux);
      count = 0;
      countA = 0;
      countB = 0;
      errors = 0;
      portEXIT_CRITICAL(&mux);
      Serial.println("Encoder reset");
    }
  }
  if (running && millis() - startTime >= RUN_TIME) {
    stopMotor();
  }
  if (millis() - lastPrint >= 500) {
    lastPrint = millis();
    portENTER_CRITICAL(&mux);
    long c = count;
    long a = countA;
    long b = countB;
    long e = errors;
    portEXIT_CRITICAL(&mux);
    Serial.printf("Count: %ld | A: %ld | B: %ld | Errors: %ld\n", c, a, b, e);
  }
}
