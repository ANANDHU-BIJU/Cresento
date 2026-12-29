#!/usr/bin/env bash
# Cresento | Pi Camera Module 2 NoIR (IMX219), new streaming example
# Recorded stopwatch snapshots (requested mode, approximate visible delay):
# 480p30  306 ms      480p60  222 ms (selected for driving trials)
# 720p30  347 ms      720p60  stale frame, no valid latency reading
# Single observations do not establish typical delay or delivered FPS.
#
# Original stack: rpicam-vid, H.264 over TCP and a Windows Python GUI
# with Tkinter, python-vlc and desktop VLC. The launcher used NoIR tuning.
# This standalone check uses Bash and rpicam-apps on the Pi, plus VLC
# on a trusted local network. No Python packages needed. It uses default
# tuning unless TUNING_FILE points to the installed imx219_noir.json.
#
# Stop any existing stream. Run: bash stream.sh 480p60
# Open tcp/h264://<PI_IP>:8888 in VLC. The listener is unauthenticated.
# Film a running stopwatch. Photograph the clock and laptop together,
# subtract the displayed times and repeat. Log freezes separately.
# Keep VLC caching fixed between modes. Press Ctrl+C to stop.
set -eu
case "${1:-480p60}" in
  480p30|480p60) width=640; height=480 ;;
  720p30|720p60) width=1280; height=720 ;;
  *) echo "Choose 480p30, 480p60, 720p30 or 720p60" >&2; exit 2 ;;
esac
mode=${1:-480p60}
extra=()
if [[ -n ${TUNING_FILE:-} ]]; then
  [[ -r "$TUNING_FILE" ]] || { echo "Cannot read tuning file" >&2; exit 1; }
  extra+=(--tuning-file "$TUNING_FILE")
fi
exec rpicam-vid -t 0 -n --width "$width" --height "$height" \
  --framerate "${mode##*p}" --codec h264 --bitrate 1500000 \
  --inline --intra 30 "${extra[@]}" --listen -o tcp://0.0.0.0:8888
