#!/usr/bin/env bash
# Separate voices from music with demucs (inside VoiceStudio's own Python, read-only use), transcribe locally,
# then measure delivery. Usage: tools/vo_study_sep.sh <name>:<lang>:<video> …
set -uo pipefail
cd "$(dirname "$0")/../../.."
O=projects/voice-led-pilot/analysis/vo_study
VSPY="$HOME/Library/Application Support/VoiceStudio/runtime/project/.venv/bin/python"
mkdir -p $O/mix $O/sep
args=()
for spec in "$@"; do
  IFS=: read -r name L vid <<< "$spec"
  [ -f $O/mix/$name.wav ] || ffmpeg -v error -y -i "$vid" -vn -ac 2 -ar 44100 $O/mix/$name.wav
  [ -f $O/sep/htdemucs/$name/vocals.wav ] || "$VSPY" -I -m demucs --two-stems vocals -n htdemucs -o $O/sep $O/mix/$name.wav >/dev/null 2>&1 || echo "demucs fail $name"
  v=$O/sep/htdemucs/$name/vocals.wav
  [ -f $O/voice_$name.wav ] || ffmpeg -v error -y -i $v -ac 1 -ar 48000 $O/voice_$name.wav
  [ -f $O/transcripts/voice_$name.json ] || .venv/bin/python scripts/transcribe_local.py $O/voice_$name.wav --edit-dir $O --language $L --model large-v3-turbo --force >/dev/null 2>&1
  args+=("$name=$O/voice_$name.wav:$O/transcripts/voice_$name.json")
  echo "done $name"
done
.venv/bin/python projects/voice-led-pilot/tools/vo_delivery.py "${args[@]}" -o $O/delivery_study.json 2>&1 | grep -v -i warn
