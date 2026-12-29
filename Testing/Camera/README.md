# NoIR camera stream test

[Open stream.sh](stream.sh) · Raspberry Pi Camera Module 2 NoIR · H.264 over TCP

Compare how quickly a live scene appears on the laptop at four requested capture settings.

## Requirements

- Raspberry Pi with the IMX219 camera connected and detected by `rpicam-hello --list-cameras`
- Bash and `rpicam-apps` on the Pi, including `rpicam-vid`
- VLC on a laptop connected to the same trusted local network

The original laptop interface used Python, Tkinter and python-vlc. This standalone check uses desktop VLC directly. The TCP listener has no authentication.

## Run

Stop any other camera stream. From the repository root on the Pi, run one mode at a time.

```bash
bash Testing/Camera/stream.sh 480p60
```

In VLC, open a network stream using `tcp/h264://<PI_IP>:8888`, replacing `<PI_IP>` with the Pi address. Press Ctrl+C on the Pi to stop. The script uses 1.5 Mbit/s H.264 with inline headers and an intra interval of 30. To use NoIR tuning, set `TUNING_FILE` to the installed `imx219_noir.json` path before starting.

## Compare modes

Point the camera at a running stopwatch. Photograph the stopwatch and the laptop image together. Subtract the relayed reading from the live reading. Repeat with fixed VLC caching and record freezes separately.

| Mode argument | Earlier stopwatch observation |
| --- | --- |
| `480p30` | About 306 ms |
| `480p60` | About 222 ms, selected for driving trials |
| `720p30` | About 347 ms |
| `720p60` | Stale frame, no valid delay reading |

These were individual observations from the original setup. Delivered frame rate and typical latency remain unmeasured. The new script's command arguments have been checked with a mock executable. Hardware validation is pending.
