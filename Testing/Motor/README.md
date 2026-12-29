# Motor direction test

[Open Motor.ino](Motor.ino) · ESP32 · TB6612FNG · GM25-370CA

Send a single command to pulse motor A for 400 ms. Motor B stays disabled. This sketch checks wheel direction and the stop command with the wheels off the ground.

## Setup

Use Arduino IDE with the **Arduino-ESP32 3.x** board package. The sketch uses the bundled Arduino GPIO, Serial and LEDC PWM APIs. No external motor library is required.

| PCB03 signal | ESP32 GPIO |
| --- | --- |
| STBY | 4 |
| PWMA, AIN1, AIN2 | 25, 15, 33 |
| PWMB, BIN1, BIN2 | 13, 14, 2 |

Check the wires against this table before applying power. Early bench wiring differed. Secure the chassis with both wheels clear, use a hardware pull-down on STBY and keep a physical power disconnect within reach. Use a current-limited motor supply with a common ground.

## Run

1. With motor power disconnected, open `Motor.ino`, select the ESP32 board and port, and upload.
2. Open Serial Monitor at **115200 baud** with **No line ending**. Wait for the ready message before enabling the motor supply.
3. Send `f` once. Check which way the wheel moves and wait for it to stop.
4. Send `r` once. Check for opposite rotation. Send `s` during a pulse to disable the driver early.

The sketch uses 15 kHz PWM and a duty setting of 100 out of 255. If the wheel stalls, disconnect power and check the driver, supply and mechanical load before retrying.

## Earlier bench observations

Motor 1 ran in both directions, and the robot drove under its own weight. The team did not record loaded RPM, peak current or endurance. This later diagnostic has only been checked with simulated inputs. It does not reproduce the full-load trial.
