# Quadrature encoder test

> **Early breadboard wiring only. Do not flash these GPIO assignments to PCB03.**

Open [EncoderTest.ino](EncoderTest/EncoderTest.ino) separately in Arduino IDE with Arduino-ESP32 3.x and the bundled Arduino.h. Set Serial Monitor to 115200 baud. Send one lowercase command at a time. This reconstructed sketch has been simulated and still needs an ESP32 build and hardware retest.

## Setup and checks

Disconnect motor power. Keep the encoder powered with 3.3 V signals and a common ground. Connect A to GPIO36 and B to GPIO39. The sketch uses Arduino CHANGE interrupts and bundled FreeRTOS critical sections. It does not control motor pins.

Send `r` while stationary. Mark the wheel, rotate one full turn by hand and read the absolute change in Count. Reverse to check that the sign changes. Repeat for consistency.

Every 500 ms the sketch prints signed Count, cumulative A and B edges and Errors. Errors increases when both bits appear to change at once. Check wiring and repeat slowly if this rises. The earlier reading of 21,320 was cumulative and does not establish counts per revolution.
