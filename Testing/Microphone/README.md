# INMP441 microphone test

[Open capture.py](capture.py) · Raspberry Pi · I²S input

Compare the left and right input levels over five seconds. This local test helps identify which I²S slot carries the microphone signal before introducing Wi-Fi or video.

## Requirements

- Raspberry Pi with the INMP441 connected and an ALSA capture device configured. The earlier setup used the Google Voice HAT overlay.
- Python 3.8+ with the built-in `math`, `struct`, `subprocess` and `sys` modules
- `arecord` from `alsa-utils`. No pip packages are needed.

## Run

Stop the audio server to release the device. From the repository root on the Pi, list the capture devices.

```bash
arecord -l
```

Replace `1,0` below with the card and device numbers for the microphone. Run once in a quiet room and again while speaking at a fixed distance.

```bash
python3 Testing/Microphone/capture.py hw:1,0
```

The script requests stereo S32_LE samples at 48 kHz. It prints each channel's RMS level in dBFS or `silent` for all-zero samples. It saves no recording.

## Interpret the result

Look for a repeatable increase when speaking. A reading closer to 0 dBFS indicates a stronger signal. If neither slot responds, check the device selection, supported capture format and I²S wiring. Confirm the channel-select pin before choosing a slot.

## Earlier bench observations

Speech reached the laptop, but volume was a concern and audio lagged with video active. The launcher selected the right channel while the standalone server defaulted to the left. The original Windows client used Python, Tkinter and sounddevice. This later local check has been exercised with synthetic samples only. It cannot measure transport delay.
