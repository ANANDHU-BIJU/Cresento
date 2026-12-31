#!/usr/bin/env bash
# Raspberry Pi 4 + Camera V2 NoIR. Stop the combined hotspot launcher first.
# Laptop on Cresento-AP -> VLC -> Open Network Stream -> tcp/h264://10.42.0.1:8888
# Stop with Ctrl+C. The frame rate below is the requested acquisition rate.
set -eu
exec rpicam-vid -t 0 -n --width 854 --height 480 --framerate 60 \
  --bitrate 1500000 --codec h264 --inline --intra 30 \
  --tuning-file /usr/share/libcamera/ipa/rpi/vc4/imx219_noir.json \
  --listen -o tcp://0.0.0.0:8888
