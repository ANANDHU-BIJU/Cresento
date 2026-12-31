# Motor and encoder reference

> **Early breadboard wiring only. Do not flash these GPIO assignments to PCB03.**

Open [MotorEncoder10s.ino](MotorEncoder10s.ino) separately in Arduino IDE with Arduino-ESP32 3.x and the bundled Arduino.h. Set Serial Monitor to 115200 baud. Send one lowercase command at a time. This reconstructed sketch has been simulated and still needs an ESP32 build and hardware retest.

## Setup and checks

Reassembled from the 13 December code excerpts. Use the separate tests first. With power disconnected, secure the chassis, raise the wheels and isolate motor B. Keep a physical power disconnect accessible.

| PWMA | AIN1 | AIN2 (BIN1 in code) | STBY | Encoder A | Encoder B |
| --- | --- | --- | --- | --- | --- |
| GPIO14 | GPIO33 | GPIO25 | GPIO23 | GPIO36 | GPIO39 |

Use 3.3 V encoder logic and a common ground. The sketch uses Arduino PWM, GPIO interrupts and bundled FreeRTOS critical sections.

Send `f` for up to **10 seconds** of forward motion at **234/255 PWM**. Send `s` to stop early or `r` while stopped to reset counts. Read Count, A, B and Errors every 500 ms. Actual motor voltage under load was not measured.
