# TB6612FNG motor test

> **Early breadboard wiring only. Do not flash these GPIO assignments to PCB03.**

Open [MotorTest.ino](MotorTest/MotorTest.ino) separately in Arduino IDE with Arduino-ESP32 3.x and the bundled Arduino.h. Set Serial Monitor to 115200 baud. Send one lowercase command at a time. This reconstructed sketch has been simulated and still needs an ESP32 build and hardware retest.

## Setup and checks

With power disconnected, verify channel A, isolate motor B and raise both wheels. Keep a physical power disconnect accessible.

| PWMA | AIN1 | AIN2 | STBY |
| --- | --- | --- | --- |
| GPIO14 | GPIO33 | GPIO25 | GPIO23 |

The old label BIN1 on GPIO25 refers to AIN2 here. The sketch uses Arduino GPIO and `analogWrite`. Initial PWM is 128/255.

Send `f` for forward or `b` for reverse for up to three seconds. Send `s` to stop early. Wait for the wheel to stop before reversing. While stopped, use `+` or `-` for 25-count steps bounded by 0 and 255. Zero prevents starting.

Earlier tests demonstrated both directions and driving under the robot's weight. This isolated check does not measure loaded speed or current.
