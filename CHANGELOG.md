# Changelog

## 2027-01-01

- Chose the DRV5032 Hall sensor provisionally for the D500 lift. The design uses one sensor at each end of travel and a single magnet on the carriage.
- The proposed timing belt and upper pulley did not fit the available space in CAD. The drive mechanism remains open, and the sensor positions still need a physical check.

## 2026-12-31

- Added [D500 LiDAR tests on a Windows laptop](Testing/LiDAR/Windows/README.md) with PowerShell instructions, live USB scanning, stationary change detection and offline mapping. The scan matching test uses simulated movement.

## 2026-12-30

- Added [test programs and setup guides](README.md#bench-tests) for the motor, encoder, camera, microphone and speaker. We wrote these examples after the original bench sessions and checked them with simulated inputs. We still need to run them on the robot.

## 2026-12-29

- Published the three [KiCad projects](Hardware/) for power distribution, Raspberry Pi sensors and ESP32 motor control.
- Added a [front view of the prototype design](Documentation/assets/cresento-prototype.webp) to the README.

## 2026-12-28

- We fixed the outline of the power distribution board (PCB01). We’ll keep its dimensions unchanged while checking the fit of the remaining boards. Panel spacing and fabrication approval are still pending.
- We measured the TB6612FNG motor driver module and kept the existing footprint for now. We still need to check the distance between the two pin rows before fabrication.
- We added teardrops where the USB-C power traces narrow near the connector pads on PCB02.

## 2026-12-27

- We chose a 100 × 100 mm panel as the target for the layout review to reduce fabrication costs.

## 2026-12-26

- Created the public Cresento repository and organized the project directories.
- The first fabricator declined our PCB order because we combined several designs on one panel. We compared alternative quotes and asked another fabricator to confirm whether it can make the panel as submitted and whether extra charges apply.
