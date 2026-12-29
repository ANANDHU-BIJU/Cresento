/*
  Cresento | Encoder A, manual rotation
  New diagnostic sketch. The original bench library is unconfirmed.
  Requires Arduino-ESP32 3.x (Arduino.h, Serial, GPIO, interrupts and
  the bundled FreeRTOS critical-section primitives). No external library.

  Recorded: ESP32 counted forward motion from 17696 to 21320 in one
  sequence. A separate print showed A=13560, B=13560, Errors=0.
  These are cumulative readings. Counts per revolution remain unknown.

  Disconnect motor power. Use 3.3 V logic and a common ground. Verify
  PCB03 encoder A on GPIO34/35 (B uses 36/39). These inputs lack internal
  pull-ups. Provide external 3.3 V pull-ups if required by the sensor.
  Open Serial Monitor at 115200. Mark the wheel. Note the initial count,
  turn slowly through 10 full turns, then divide the absolute change by 10.
  Reverse to the mark and check that the count returns near the start.
  Repeat if invalid transitions increase. Sign depends on channel order.
*/
#include <Arduino.h>

constexpr int phaseA = 34, phaseB = 35, standbyPin = 4;
portMUX_TYPE lockAB = portMUX_INITIALIZER_UNLOCKED;
volatile int32_t ticks = 0;
volatile uint32_t invalid = 0;
volatile int previousAB = 0;

int readAB() {
  return (digitalRead(phaseA) << 1) | digitalRead(phaseB);
}

void onEdge() {
  static const int delta[] = {0,1,-1,0, -1,0,0,1, 1,0,0,-1, 0,-1,1,0};
  portENTER_CRITICAL_ISR(&lockAB);
  int next = readAB();
  if ((previousAB ^ next) == 3) ++invalid;
  ticks += delta[previousAB * 4 + next];
  previousAB = next;
  portEXIT_CRITICAL_ISR(&lockAB);
}

void setup() {
  pinMode(standbyPin, OUTPUT);
  digitalWrite(standbyPin, LOW);
  Serial.begin(115200);
  pinMode(phaseA, INPUT);
  pinMode(phaseB, INPUT);
  previousAB = readAB();
  attachInterrupt(phaseA, onEdge, CHANGE);
  attachInterrupt(phaseB, onEdge, CHANGE);
  Serial.println("ticks,invalid_transitions");
}

void loop() {
  portENTER_CRITICAL(&lockAB);
  int32_t count = ticks;
  uint32_t errors = invalid;
  portEXIT_CRITICAL(&lockAB);
  Serial.printf("%ld,%lu\n", (long)count, (unsigned long)errors);
  delay(250);
}
