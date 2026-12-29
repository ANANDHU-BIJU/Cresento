# Speaker playback test

[Open playback.py](playback.py) · Raspberry Pi · MAX98357A I²S amplifier

Check that the intended speaker produces two short tones without using the laptop, microphone or network.

## Requirements

- Raspberry Pi with the I²S playback device configured, MAX98357A amplifier and a compatible speaker. The project specifies a 4 Ω, 3 W speaker.
- Python 3.8+ with built-in `math`, `struct`, `subprocess` and `sys` modules
- `aplay` from `alsa-utils`. No pip packages are needed.

## Run

Start at low amplifier gain and stop the audio server. From the repository root on the Pi, list the playback devices.

```bash
aplay -l
```

Identify the I²S amplifier output. Replace `1,0` with its card and device numbers.

```bash
python3 Testing/Speaker/playback.py plughw:1,0
```

Listen for a 440 Hz tone followed by a higher 660 Hz tone. Each lasts 250 ms with a short fade at either end. The script sends identical samples to both channels as 48 kHz signed 16-bit audio.

## Interpret the result

Confirm that both tones come from the robot speaker. If the headphones play instead, check the selected ALSA device. If the output is silent, verify amplifier power, enable state and I²S connections before increasing gain.

## Earlier bench observations

Laptop-to-robot speech worked, with concerns about volume. Earlier checks also used the headphone output, so the final PCB02 amplifier path still needs confirmation. The original push-to-talk client used Python, Tkinter and sounddevice. This later diagnostic has been checked for PCM duration, amplitude and channel agreement only. It does not test speech quality or network delay.
