#!/bin/zsh
# shadi-embarrassment: one LTX-2.3 local run, capped, with Premiere closed.
# Pattern from projects/_hqtest/tools/ltx_rerun_20261203.sh (studio/reviews/ltx-2.3-local-test-2026-11-23.md).
# Usage: tools/ltx_run.sh <name> <cap_seconds> <ltx-2-mlx subcommand and args...>
# Local weights only (no downloads). Output and logs go under renders/ai/ltx/ (git-ignored).
cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
L=.vendor/ltx-2-mlx/.venv/bin/ltx-2-mlx
D=${LTX_OUT_DIR:-projects/shadi-embarrassment/renders/ai/ltx}
mkdir -p $D/logs
name=$1 cap=$2; shift 2
if ps -axo comm | grep -q 'MacOS/Adobe Premiere Pro'; then echo "Premiere is open: not running"; exit 2; fi
echo "start $(date +%H:%M:%S) swap: $(sysctl -n vm.swapusage)"
start=$(date +%s)
/usr/bin/time -l $L "$@" --model .vendor/ltx-models/ltx-2.3-mlx-q4 --gemma .vendor/ltx-models/gemma-3-12b-it-4bit \
  > $D/logs/$name.log 2>&1 &
pid=$!
while kill -0 $pid 2>/dev/null; do
  sleep 10
  if (( $(date +%s) - start > cap )); then
    pkill -P $pid; kill $pid 2>/dev/null
    echo "$name TIMEOUT after ${cap}s swap: $(sysctl -n vm.swapusage)"; exit 1
  fi
done
wait $pid; rc=$?
peak=$(awk '/maximum resident set size/{printf "%.1f GB", $1/1073741824}' $D/logs/$name.log)
echo "$name rc=$rc secs=$(( $(date +%s) - start )) peak_rss=$peak end swap: $(sysctl -n vm.swapusage)"
