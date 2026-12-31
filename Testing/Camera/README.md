# NoIR V2 live stream

[camera_test.sh](camera_test.sh) wraps the earlier Pi command. The wrapper still needs hardware verification.

## Run

From the repository root use `bash Testing/Camera/camera_test.sh`. From the extracted Cresento directory use `bash Pi/camera_test.sh`.

## Setup and checks

Requires Bash, rpicam-apps and a Raspberry Pi with the IMX219 detected by `rpicam-vid --list-cameras`. Check that `/usr/share/libcamera/ipa/rpi/vc4/imx219_noir.json` exists.

Stop the combined launcher. Connect the laptop to Cresento-AP and open `tcp/h264://10.42.0.1:8888` in VLC after starting the script. Substitute the Pi address if different. Use a trusted network. Press Ctrl+C on the Pi to stop.

The script requests **854 × 480 at 60 fps** over TCP with 1.5 Mbit/s H.264. The earlier 480p60 stopwatch snapshot showed about 222 ms delay. Delivered frame rate and typical delay still need measurement.
