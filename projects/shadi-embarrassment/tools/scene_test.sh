#!/bin/zsh
# Two test scenes: photo pinned as frame 0, softly re-anchored at the last frame (identity), 1280x704, 97 frames at 24 fps.
cd /Users/SATYAJIT.MALL/Documents/reels-studio || exit 1
R=projects/shadi-embarrassment/tools/ltx_run.sh; D=projects/shadi-embarrassment/renders/ai/scenes
for n in s04 s14; do
  $R scene_$n 1500 generate --prompt "$(cat $D/in/${n}_prompt.txt)" --image $D/in/${n}_1280x704.png 0 1.0 --image $D/in/${n}_1280x704.png 96 0.5 guide \
     --width 1280 --height 704 --frames 97 --frame-rate 24 --seed 7 --distilled --low-ram --no-audio --output $D/test_$n.mp4
done
