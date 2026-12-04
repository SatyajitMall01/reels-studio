#!/usr/bin/env bash
# Batch: extract, clean (VoiceStudio, local), transcribe (local Whisper) and measure the voiced reels of the
# director's Reel Concepts collection. Usage: tools/vo_ref_batch.sh <lang:num> …   (lang hi|en|bn|ur)
set -uo pipefail
cd "$(dirname "$0")/../../.."
R=projects/_hqtest/references/reel-concepts/video
O=projects/voice-led-pilot/analysis/vo_refs
CLI=/Applications/VoiceStudio.app/Contents/Resources/cli/voicestudio
args=()
for spec in "$@"; do
  L=${spec%%:*}; n=${spec##*:}; f=$(ls $R/${n}_*.mp4 2>/dev/null | head -1)
  [ -z "$f" ] && { echo "no file $n"; continue; }
  [ -f $O/${n}_clean.wav ] || { ffmpeg -v error -y -i "$f" -vn -ac 1 -ar 48000 $O/${n}_mix.wav && $CLI --json audio clean $O/${n}_mix.wav -o $O/${n}_clean.wav --overwrite >/dev/null 2>&1; }
  [ "$L" = ur ] && L=hi
  [ -f $O/transcripts/${n}_clean.json ] || .venv/bin/python scripts/transcribe_local.py $O/${n}_clean.wav --edit-dir $O --language $L --model large-v3-turbo --force >/dev/null 2>&1
  args+=("$n=$O/${n}_clean.wav:$O/transcripts/${n}_clean.json")
  echo "done $n"
done
.venv/bin/python projects/voice-led-pilot/tools/vo_delivery.py "${args[@]}" -o $O/delivery_batch.json 2>&1 | grep -v -i warn
