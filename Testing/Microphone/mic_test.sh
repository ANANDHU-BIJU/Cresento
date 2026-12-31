#!/usr/bin/env bash
# Pi + INMP441. Speak for 15 seconds and watch both VU meters.
# The original hotspot launcher used the right channel. Check with arecord -l.
set -eu
if [[ -e "$HOME/test.wav" || -L "$HOME/test.wav" ]]; then
  echo 'Move or rename ~/test.wav before recording again to keep the previous take.' >&2
  exit 1
fi
exec arecord -D hw:CARD=sndrpigooglevoi,DEV=0 -c2 -r48000 -f S32_LE -V stereo -d15 "$HOME/test.wav"
