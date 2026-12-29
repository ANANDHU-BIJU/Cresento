"""Cresento | Raspberry Pi speaker output.

Recorded: speech from the laptop was audible at the robot, with volume
concerns. Earlier tests also used the headphone device. The final PCB02
MAX98357A amplifier and 4 ohm / 3 W speaker path still needs confirmation.
Listening and talking were tested separately. Full duplex remains unverified.

Original stack: Windows Python, Tkinter and sounddevice for push-to-talk,
TCP 5050 and Pi ALSA playback. This new local test requires only Python
3.8+ standard library, aplay (alsa-utils) and a configured I2S sound card.

Stop the audio server. Identify the amplifier with aplay -l. Start at low
gain. Run python3 playback.py plughw:1,0 with the actual device number.
Listen for two short tones from the intended speaker. Note distortion or
silence. This does not measure network delay or speech intelligibility.
"""
import math
import struct
import subprocess
import sys

RATE = 48000


def tones():
    audio = bytearray()
    length = RATE // 4
    for frequency in (440, 660):
        for i in range(length):
            fade = min(i, length - 1 - i, 480) / 480
            sample = int(1000 * fade * math.sin(math.tau * frequency * i / RATE))
            audio.extend(struct.pack("<hh", sample, sample))
        audio.extend(bytes(4 * length))
    return audio


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 playback.py plughw:CARD,DEVICE")
    subprocess.run([
        "aplay", "-D", sys.argv[1], "-t", "raw", "-f", "S16_LE",
        "-r", str(RATE), "-c", "2"
    ], input=tones(), check=True, timeout=6)
