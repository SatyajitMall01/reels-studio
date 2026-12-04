#!/bin/zsh
# HQ, 2026-12-03: the two LTX-2.3 local tests left over from 2026-11-23, run with Premiere closed
# (studio/reviews/ltx-2.3-local-test-2026-11-23.md). Local weights only: no downloads.
#   1. extend the real vendor shot (73 frames) by 5 latent frames (40 frames, 1.6 s)
#   2. three more seeds of the diya insert at 73 frames, same still and prompt as seed 42
# Each run is capped at 25 minutes, so a stall on swap can't hang the Mac again.
cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
L=.vendor/ltx-2-mlx/.venv/bin/ltx-2-mlx
M=.vendor/ltx-models/ltx-2.3-mlx-q4
G=.vendor/ltx-models/gemma-3-12b-it-4bit
D=projects/_hqtest/renders/ltx
mkdir -p $D/logs

run() {  # name cap_seconds command...
  local name=$1 cap=$2; shift 2
  local start=$(date +%s)
  /usr/bin/time -l "$@" > $D/logs/$name.log 2>&1 &
  local pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep 10
    if (( $(date +%s) - start > cap )); then
      pkill -P $pid; kill $pid 2>/dev/null
      echo "$name TIMEOUT after ${cap}s swap: $(sysctl -n vm.swapusage)"
      return 1
    fi
  done
  wait $pid; local rc=$?
  local peak=$(awk '/maximum resident set size/{printf "%.1f GB", $1/1073741824}' $D/logs/$name.log)
  echo "$name rc=$rc secs=$(( $(date +%s) - start )) peak_rss=$peak"
}

echo "start $(date +%H:%M:%S) swap: $(sysctl -n vm.swapusage)"
if ps -axo comm | grep -q 'MacOS/Adobe Premiere Pro'; then  # the app itself, not its leftover crash handler
  echo "Premiere is open: not running"; exit 2
fi

run extend_seed42 1500 $L extend --prompt "$(cat $D/in/vendor_extend_prompt.txt)" \
  --video $D/in/vendor_73f_1280x704.mp4 --extend-frames 5 --distilled --low-ram \
  --model $M --gemma $G --seed 42 --output $D/vendor_extend_seed42.mp4

for s in 7 123 2026; do
  run insert73_seed$s 1500 $L generate --prompt "$(cat $D/in/S12_prompt_ltx.txt)" \
    --image $D/in/S12_first_1280x704.png --width 1280 --height 704 --frames 73 --frame-rate 25 \
    --seed $s --distilled --low-ram --no-audio --model $M --gemma $G \
    --output $D/S12_ltx_73f_seed$s.mp4
done
echo "end $(date +%H:%M:%S) swap: $(sysctl -n vm.swapusage)"
