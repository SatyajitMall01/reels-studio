#!/bin/zsh
# shadi-embarrassment v2: four more photos brought to life (still -> 57 frames, 30 fps, 1.9 s), seed 7, one at a time.
cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1
R=projects/shadi-embarrassment/tools/ltx_run.sh; D=projects/shadi-embarrassment/renders/ai/ltx
for spec in "p41 768 1024" "p03 1024 768" "p14 768 1024" "p34 768 1024"; do
  set -- ${=spec}; n=$1; w=$2; h=$3
  $R v2_${n}_s7 1500 generate --prompt "$(cat $D/in/${n}_prompt.txt)" --image $D/in/${n}_${w}x${h}.png \
     --width $w --height $h --frames 57 --frame-rate 30 --seed 7 --distilled --low-ram --no-audio --output $D/v2_${n}_s7.mp4
done
echo "batch v2 end $(date +%H:%M:%S) swap: $(sysctl -n vm.swapusage)"
