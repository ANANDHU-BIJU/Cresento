#!/usr/bin/env bash
# Pi + MAX98357A. Use the low tone first, with the speaker away from your ear.
# Run aplay -l to verify the Voice HAT playback device.
set -eu
if [[ $# == 0 ]]; then set -- low; fi
case "$1" in
  low|high) ;;
  recording) exec aplay -D plughw:CARD=sndrpigooglevoi,DEV=0 "$HOME/test.wav" ;;
  *) echo 'Usage: bash speaker_test.sh [low|high|recording]' >&2; exit 2 ;;
esac
work=$(mktemp -d)
trap 'rm -f "$work/low.wav" "$work/high.wav"; rmdir "$work"' EXIT
cd "$work"
if [[ "$1" == low ]]; then
  ffmpeg -y -f lavfi -i "sine=frequency=800:sample_rate=48000:duration=3" -af "volume=0.5" -ac 2 -c:a pcm_s32le low.wav
  aplay -D hw:CARD=sndrpigooglevoi,DEV=0 low.wav
else
  ffmpeg -y -f lavfi -i "sine=frequency=800:sample_rate=48000:duration=3" -af "volume=2" -ac 2 -c:a pcm_s32le high.wav
  aplay -D hw:CARD=sndrpigooglevoi,DEV=0 high.wav
fi
