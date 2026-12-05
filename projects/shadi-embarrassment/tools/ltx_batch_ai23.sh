#!/bin/zsh
# shadi-embarrassment: AI-2 (#47 model pose, 640x640) and AI-3 (#43 tiara nod, 768x1024), 3 seeds each, still -> 57 frames
# at 30 fps (1.9 s), one at a time through tools/ltx_run.sh (Premiere must be closed; each run capped at 25 min).
cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1
R=projects/shadi-embarrassment/tools/ltx_run.sh
D=projects/shadi-embarrassment/renders/ai/ltx
for s in 42 7 123; do
  $R ai2_p47_s$s 1500 generate --prompt "$(cat $D/in/p47_prompt.txt)" --image $D/in/p47_640x640.png \
     --width 640 --height 640 --frames 57 --frame-rate 30 --seed $s --distilled --low-ram --no-audio \
     --output $D/ai2_p47_s$s.mp4
done
for s in 42 7 123; do
  $R ai3_p43_s$s 1500 generate --prompt "$(cat $D/in/p43_prompt.txt)" --image $D/in/p43_768x1024.png \
     --width 768 --height 1024 --frames 57 --frame-rate 30 --seed $s --distilled --low-ram --no-audio \
     --output $D/ai3_p43_s$s.mp4
done
echo "batch end $(date +%H:%M:%S) swap: $(sysctl -n vm.swapusage)"
