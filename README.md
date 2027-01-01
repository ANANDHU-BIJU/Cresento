<h1 align="center">
  <img src="Documentation/assets/cresento-pcb03.png" width="100%" alt="Cresento — Remote inspection robot prototype. Detail from the PCB03 motor control board.">
</h1>

<p align="center">
  <a href="#the-three-boards"><strong>Boards</strong></a> &nbsp; · &nbsp;
  <a href="#bench-tests"><strong>Bench tests</strong></a> &nbsp; · &nbsp;
  <a href="CHANGELOG.md"><strong>Changelog</strong></a>
</p>

**What’s around the next corner?** We’re building Cresento so you can send a small robot down a narrow passage and see what it sees from your laptop. You can hear what’s happening beyond the camera’s view and talk to someone out of sight.

<p align="center">
  <a href="Documentation/assets/cresento-prototype.webp">
    <img src="Documentation/assets/cresento-prototype.webp" width="100%" alt="Front view of the Cresento prototype with two large treaded wheels, a central camera assembly and a top-mounted LiDAR housing">
  </a>
  <br>
  <em>Cresento prototype design · Front view</em>
</p>

Cresento sets up its own Wi-Fi network, so live video and two-way audio work without internet access. Our goal is to let you steer from the same screen and mark sounds or heat signatures on a map as you explore.

## The three boards

The banner shows a close-up of PCB03, our ESP32 motor control board.

| KiCad project | Files |
| --- | --- |
| [**PCB01 · Power**](Hardware/PCB01_Power_Distribution/)<br>Battery input, fuses and power distribution for the motors and electronics. | [Schematic](Hardware/PCB01_Power_Distribution/PCB01_Power_Distribution.kicad_sch)<br>[Layout](Hardware/PCB01_Power_Distribution/PCB01_Power_Distribution.kicad_pcb) |
| [**PCB02 · Sensing**](Hardware/PCB02_Raspberry_Pi_Sensors/)<br>Raspberry Pi connections for audio, thermal sensing and LiDAR. | [Schematic](Hardware/PCB02_Raspberry_Pi_Sensors/PCB02_Raspberry_Pi_Sensors.kicad_sch)<br>[Layout](Hardware/PCB02_Raspberry_Pi_Sensors/PCB02_Raspberry_Pi_Sensors.kicad_pcb) |
| [**PCB03 · Motion**](Hardware/PCB03_ESP32_Motor_Control/)<br>ESP32 connections for the motor driver, wheel encoders and motion sensor. | [Schematic](Hardware/PCB03_ESP32_Motor_Control/PCB03_ESP32_Motor_Control.kicad_sch)<br>[Layout](Hardware/PCB03_ESP32_Motor_Control/PCB03_ESP32_Motor_Control.kicad_pcb) |

Download the repository and open the selected board’s `.kicad_pro` file in KiCad 10. Check the [hardware review notes](Hardware/#review-before-fabrication) before ordering PCBs.

## Bench tests

### Test code

> **Breadboard wiring only. Do not flash these sketches to PCB03.** Check the guide for each test before connecting power. Secure the chassis, raise the wheels and isolate motor B for powered checks.

The Pi scripts wrap commands recovered from the December tests. Stop the combined launcher and run one script at a time from the repository root. The ESP32 sketches were reconstructed from earlier code excerpts. Upload one at a time in Arduino IDE with Arduino-ESP32 and use Serial Monitor at 115200 baud. These copies still need hardware verification.

| Setup guide | Source code | How to run |
| --- | --- | --- |
| [Camera](Testing/Camera/README.md) | [camera_test.sh](Testing/Camera/camera_test.sh) | `bash Testing/Camera/camera_test.sh` — Request 854 × 480 at 60 fps. Open `tcp/h264://10.42.0.1:8888` in VLC on Cresento-AP. |
| [Microphone](Testing/Microphone/README.md) | [mic_test.sh](Testing/Microphone/mic_test.sh) | `bash Testing/Microphone/mic_test.sh` — Record 15 seconds to `~/test.wav`. Move any previous recording first. |
| [Speaker](Testing/Speaker/README.md) | [speaker_test.sh](Testing/Speaker/speaker_test.sh) | `bash Testing/Speaker/speaker_test.sh` — Play an 800 Hz tone for 3 seconds. Append `recording` for the microphone take. |
| [Motor](Testing/Motor/README.md) | [MotorTest.ino](Testing/Motor/MotorTest/MotorTest.ino) | `f` forward or `b` reverse for 3 seconds, `s` stop, `+` or `-` adjust PWM while stopped. |
| [Encoder](Testing/Encoder/README.md) | [EncoderTest.ino](Testing/Encoder/EncoderTest/EncoderTest.ino) | Turn by hand with motor power disconnected. Send `r` while still to reset. |
| [Combined reference](Testing/MotorEncoder10s/README.md) | [MotorEncoder10s.ino](Testing/MotorEncoder10s/MotorEncoder10s.ino) | `f` forward for up to 10 seconds at PWM 234/255, `s` stop, `r` reset when stopped. |
| [D500 LiDAR · Windows laptop](Testing/LiDAR/Windows/README.md) | [d500_test.py](Testing/LiDAR/Windows/d500_test.py) | From `Testing/LiDAR/Windows`, run `python d500_test.py COM5` in PowerShell. Use the USB adapter’s actual COM port. |

### Observations from the original bench sessions

- **Camera** — At the same 60 fps setting, 480p felt more responsive than 720p. We still need to measure the frame rate the laptop actually receives.
- **Audio** — We could talk and listen in both directions. Running audio and video together over the robot’s hotspot introduced noticeable lag.
- **Drive** — We tested the motors under the robot’s full weight and confirmed that the encoders registered wheel movement.

- **D500 LiDAR on a Windows laptop** — We captured five stationary scans over USB to build a 5 cm occupancy grid and replayed 446 scans from a separate change test. [See the results and limitations](Testing/LiDAR/Windows/README.md#bench-results).

> **Next test** — With video and audio running together, measure the time between a steering command and the first visible turn on the laptop.

## In development

**D500 LiDAR lift** — We plan to use two fixed Hall sensors and a magnet on the moving carriage to detect when the LiDAR is fully raised or lowered. We still need to choose a drive mechanism that fits inside the shell and test both stopping positions.

The three board designs are available now. We’ll add the [mechanical files](Mechanical/), [ESP32 firmware](Firmware/), [Pi and laptop software](Software/), [additional test results](Testing/) and [design notes](Documentation/) as the prototype progresses.
