# INMP441 recording test

[mic_test.sh](mic_test.sh) wraps the earlier Pi command. The wrapper still needs hardware verification.

## Run

From the repository root use `bash Testing/Microphone/mic_test.sh`. From the extracted Cresento directory use `bash Pi/mic_test.sh`.

## Setup and checks

Requires Bash and ALSA `arecord` from `alsa-utils`. Stop the combined launcher and check `arecord -l` for `sndrpigooglevoi`, device 0. The earlier I²S setup used `dtoverlay=googlevoicehat-soundcard` and `dtparam=i2s=on`.

Move any existing `~/test.wav` first. The script refuses to overwrite it. Speak for **15 seconds** and watch the stereo meters. One active channel is expected with one microphone. The earlier launcher selected the right channel. Verify the slot against the wiring.

The file contains stereo 48 kHz S32_LE PCM. Keep recordings private. This local check does not measure the audio lag previously observed with video.
