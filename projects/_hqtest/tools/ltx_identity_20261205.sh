#!/bin/zsh
# HQ, 2026-12-05: the MLX port's identity recipe (an edge control clip + Lightricks' Union Control IC-LoRA)
# on one photo that drifted in a reel (studio/reviews/ltx-cinema-repos-2026-12-05.md, §1 and §6).
# Local weights only: nothing is uploaded or downloaded by this script. Premiere must be closed.
#
# Usage: ltx_identity_20261205.sh <run> [<run> ...]
#   smoke   25 frames at 640x384: does the adapter load on the 4-bit pack and finish
#   static  the recipe as written: the photo's edges repeated on every frame, static-camera prompt
#   static7 static again with rot6's seed (7): is the brightness sag of `static` the seed or the still control clip
#   rot6    the camera move put in the control clip: edges of the photo turning 6 degrees, rotating-camera prompt
#   dense   static again with a denser edge map (low 0.04, high 0.12), for a face the default map barely draws
#   half    static again with the control at attention strength 0.5, to see how much motion comes back
# Each run is capped, so a stall on swap can't hang the Mac.
cd "${0:A:h}/../../.." || exit 1  # the studio root
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
# A 4-bit pack re-quantises a fused LoRA and loses most of its update (the port's notes, "LoRA mode"):
# keep the adapter as a run-time addition instead.
export LTX2_LORA_MODE=${LTX2_LORA_MODE:-unfused}
L=.vendor/ltx-2-mlx/.venv/bin/ltx-2-mlx
M=.vendor/ltx-models/ltx-2.3-mlx-q4
G=.vendor/ltx-models/gemma-3-12b-it-4bit
A=.vendor/ltx-models/ic-lora-union-control/ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors
D=projects/_hqtest/renders/ltx/identity
mkdir -p $D/logs

LOOK="Realistic skin and faces, natural colours as in the photo, no added colour grading, cinematic 35 mm film shot."
P_STATIC="Seen from directly above, three young Indian men lie side by side on a patterned rug in warm red light, looking up at the camera. They burst out laughing together, shoulders shaking; the one on the right waves up at the camera, and the two on the right lean their heads toward each other, laughing. Static camera looking straight down; the camera does not move or rotate. $LOOK"
P_ROT="Seen from above, three young Indian men lie side by side on a patterned rug in warm red light; they burst out laughing, one rolls onto another, and they wave up at the camera. Top-down camera, slowly rotating. $LOOK"

run() {  # name cap_seconds command...
  local name=$1 cap=$2; shift 2
  if [ -f $D/$name.mp4 ]; then echo "$name exists: skipped"; return 0; fi
  local start=$(date +%s)
  /usr/bin/time -l "$@" --model $M --gemma $G --output $D/$name.mp4 > $D/logs/$name.log 2>&1 &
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
  local peak=$(awk '/peak memory footprint/{printf "%.1f GB", $1/1073741824}' $D/logs/$name.log)
  echo "$name rc=$rc secs=$(( $(date +%s) - start )) peak=$peak swap: $(sysctl -n vm.swapusage)"
  return $rc
}

if ps -axo comm | grep -q 'MacOS/Adobe Premiere Pro'; then  # the app itself, not its leftover crash handler
  echo "Premiere is open: not running"; exit 2
fi
[ -f $A ] || { echo "adapter missing: $A"; exit 3; }
ps -axo comm | grep -q 'MacOS/VoiceStudio$' && echo "note: VoiceStudio is open (it holds memory)"
echo "start $(date +%H:%M:%S) lora mode: $LTX2_LORA_MODE swap: $(sysctl -n vm.swapusage)"

for r in "$@"; do
  case $r in
    smoke)
      run s46_ic_smoke 900 $L ic-lora --prompt "$P_STATIC" --lora $A 1.0 \
        --video-conditioning $D/in/s46_canny_static.mp4 1.0 --image $D/in/s46.png 0 1.0 replace \
        --width 640 --height 384 --frames 25 --frame-rate 24 --seed 11 --low-ram || exit 1 ;;
    static)
      run s46_ic_static 2400 $L ic-lora --prompt "$P_STATIC" --lora $A 1.0 \
        --video-conditioning $D/in/s46_canny_static.mp4 1.0 --image $D/in/s46.png 0 1.0 replace \
        --width 1280 --height 704 --frames 73 --frame-rate 24 --seed 11 --low-ram || exit 1 ;;
    static7)
      run s46_ic_static7 2400 $L ic-lora --prompt "$P_STATIC" --lora $A 1.0 \
        --video-conditioning $D/in/s46_canny_static.mp4 1.0 --image $D/in/s46.png 0 1.0 replace \
        --width 1280 --height 704 --frames 73 --frame-rate 24 --seed 7 --low-ram || exit 1 ;;
    rot6)
      run s46_ic_rot6 2400 $L ic-lora --prompt "$P_ROT" --lora $A 1.0 \
        --video-conditioning $D/in/s46_canny_rot6.mp4 1.0 --image $D/in/s46_rot6_first.png 0 1.0 replace \
        --width 1280 --height 704 --frames 73 --frame-rate 24 --seed 7 --low-ram || exit 1 ;;
    dense)
      run s46_ic_dense 2400 $L ic-lora --prompt "$P_STATIC" --lora $A 1.0 \
        --video-conditioning $D/in/s46_canny_static_dense.mp4 1.0 --image $D/in/s46.png 0 1.0 replace \
        --width 1280 --height 704 --frames 73 --frame-rate 24 --seed 11 --low-ram || exit 1 ;;
    half)
      run s46_ic_half 2400 $L ic-lora --prompt "$P_STATIC" --lora $A 1.0 --conditioning-strength 0.5 \
        --video-conditioning $D/in/s46_canny_static.mp4 1.0 --image $D/in/s46.png 0 1.0 replace \
        --width 1280 --height 704 --frames 73 --frame-rate 24 --seed 11 --low-ram || exit 1 ;;
    *) echo "unknown run: $r"; exit 4 ;;
  esac
done
echo "end $(date +%H:%M:%S) swap: $(sysctl -n vm.swapusage)"
