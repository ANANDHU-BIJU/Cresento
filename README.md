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

These examples were written after the bench sessions. They have been checked with simulated inputs and still need hardware verification. The original test programs are not included.

| Setup guide | Source code | How to run |
| --- | --- | --- |
| [Motor](Testing/Motor/README.md) | [Motor.ino](Testing/Motor/Motor.ino) | Open in Arduino IDE with Arduino-ESP32 3.x. Raise both wheels before sending `f`, `r` or `s` at 115200 baud. |
| [Encoder](Testing/Encoder/README.md) | [Encoder.ino](Testing/Encoder/Encoder.ino) | Flash separately with Arduino-ESP32 3.x. Disconnect motor power and turn the wheel by hand. Read counts at 115200 baud. |
| [Camera](Testing/Camera/README.md) | [stream.sh](Testing/Camera/stream.sh) | Run `bash Testing/Camera/stream.sh 480p60` on the Pi with rpicam-apps. Open the stream in VLC on the laptop. |
| [Microphone](Testing/Microphone/README.md) | [capture.py](Testing/Microphone/capture.py) | Run `python3 Testing/Microphone/capture.py hw:1,0` to compare both input channels. |
| [Speaker](Testing/Speaker/README.md) | [playback.py](Testing/Speaker/playback.py) | Start at low gain and run `python3 Testing/Speaker/playback.py plughw:1,0` to play two tones. |

Check the GPIO assignments against your wiring before flashing. Both sketches use PCB03 pins, which differ from the early bench setup. The Pi commands assume the repository root. Both audio scripts use Python 3.8+ and `alsa-utils`. Replace `1,0` with the card and device from `arecord -l` for capture or `aplay -l` for playback.

### Observations from the original bench sessions

- **Camera** — At the same 60 fps setting, 480p felt more responsive than 720p. We still need to measure the frame rate the laptop actually receives.
- **Audio** — We could talk and listen in both directions. Running audio and video together over the robot’s hotspot introduced noticeable lag.
- **Drive** — We tested the motors under the robot’s full weight and confirmed that the encoders registered wheel movement.

> **Next test** — With video and audio running together, measure the time between a steering command and the first visible turn on the laptop.

## In development

The three board designs are available now. We’ll add the [mechanical files](Mechanical/), [ESP32 firmware](Firmware/), [Pi and laptop software](Software/), [additional test results](Testing/) and [design notes](Documentation/) as the prototype progresses.
