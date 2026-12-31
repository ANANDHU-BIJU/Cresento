# MAX98357A playback test

[speaker_test.sh](speaker_test.sh) wraps the earlier Pi command. The wrapper still needs hardware verification.

## Run

From the repository root use `bash Testing/Speaker/speaker_test.sh`. From the extracted Cresento directory use `bash Pi/speaker_test.sh`.

## Setup and checks

Requires Bash, FFmpeg and ALSA `aplay` from `alsa-utils`. Stop the combined launcher and confirm `sndrpigooglevoi`, device 0 in `aplay -l`. The earlier I²S setup used `dtoverlay=googlevoicehat-soundcard` and `dtparam=i2s=on`.

Keep the speaker away from your ears. Start at low gain. Listen for a single **800 Hz tone lasting three seconds**. Confirm it comes from the speaker because earlier checks also used headphones.

Append `high` only after checking the default level. Append `recording` to play the microphone test's `~/test.wav` instead. Tone generation works without a microphone.
