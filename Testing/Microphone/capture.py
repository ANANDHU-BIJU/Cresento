"""Cresento | INMP441 I2S microphone on Raspberry Pi.

Recorded: speech reached the laptop. Volume was a concern and audio lagged
with video running. The launcher selected right, while the standalone server
defaulted to left. Check both slots on the installed breakout.

Original stack: Google Voice HAT overlay, ALSA, TCP 5050, 48 kHz mono
16-bit transport in 960-frame blocks. The Windows client used Python,
Tkinter and sounddevice. This new local test bypasses networking and video.

Requires Python 3.8+ standard library and arecord (alsa-utils). Configure
the Pi I2S sound card first. Stop the audio server and run arecord -l.
Example: python3 capture.py hw:1,0   (replace with your capture device)
Speak for five seconds. Repeat in silence. Compare each channel's RMS
between runs. A louder slot alone cannot distinguish speech from noise.
No recording is saved.
"""
import math
import struct
import subprocess
import sys

RATE = 48000
SECONDS = 5


def levels(data):
    if len(data) != RATE * SECONDS * 8:
        raise ValueError("Incomplete stereo capture")
    sums = [0, 0]
    for left, right in struct.iter_unpack("<ii", data):
        sums[0] += left * left
        sums[1] += right * right
    for name, energy in zip(("left", "right"), sums):
        rms = math.sqrt(energy / (RATE * SECONDS)) / (2**31)
        print(name, f"{20 * math.log10(rms):.1f} dBFS" if rms else "silent")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 capture.py hw:CARD,DEVICE")
    levels(subprocess.check_output([
        "arecord", "-D", sys.argv[1], "-t", "raw", "-f", "S32_LE",
        "-r", str(RATE), "-c", "2", "-d", str(SECONDS)
    ], timeout=12))
