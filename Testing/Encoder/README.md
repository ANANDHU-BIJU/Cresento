# Encoder count test

[Open Encoder.ino](Encoder.ino) · ESP32 · Quadrature encoder

Turn one wheel by hand and watch the signed count and invalid transition count. The sketch reads both edges of both channels.

## Setup

Use Arduino IDE with **Arduino-ESP32 3.x**. The sketch uses Arduino GPIO interrupts, Serial and bundled FreeRTOS critical sections. No external encoder library is required.

| PCB03 input | Channel A | Channel B |
| --- | --- | --- |
| Encoder A, selected in the sketch | GPIO34 | GPIO35 |
| Encoder B, alternate pair | GPIO36 | GPIO39 |

Disconnect motor power and keep the encoder and ESP32 powered with a common ground. Verify 3.3 V logic levels. These GPIOs have no internal pull-ups. Fit external 3.3 V pull-ups if the sensor output requires them. To check encoder B, change both `phaseA` and `phaseB` before uploading.

## Measure counts per wheel revolution

1. Upload the sketch and open Serial Monitor at **115200 baud**. Each row gives `ticks,invalid_transitions` every 250 ms.
2. Mark the wheel and record the initial row at rest.
3. Rotate slowly through exactly ten turns in one direction. Stop at the mark and record the final row.
4. Calculate `abs(final ticks - initial ticks) / 10`. Reverse ten turns and check that the count returns close to its starting value.

Swapping the channel order reverses the sign. If the invalid count increases, inspect the channel wiring and repeat more slowly. A zero error count alone cannot rule out missed edges.

## Earlier bench observations

One forward sequence rose from 17,696 to 21,320. The number of wheel revolutions was not recorded, so those readings cannot establish counts per revolution. This later sketch has been checked with simulated transitions only.
