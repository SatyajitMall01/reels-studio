#!/bin/zsh
# men-sit-alone v5c deliverables from the 4K ProRes master (same recipe as v5b)
set -e
cd /Users/SATYAJIT.MALL/Documents/reels-studio
E=projects/men-sit-alone/renders/exports; P=projects/men-sit-alone/renders/previews; V=v5c
ffmpeg -y -v error -i $E/men-sit-alone_${V}_master_4k.mov -map 0:v:0 -map 0:a:0 -vf "scale=1080:1920:flags=lanczos" -c:v prores_ks -profile:v 2 -c:a copy $E/men-sit-alone_${V}_master_1080.mov
.venv/bin/python scripts/encode_master.py $E/men-sit-alone_${V}_master_1080.mov -o $E/men-sit-alone_${V}_mix.mp4
.venv/bin/python scripts/encode_master.py $E/men-sit-alone_${V}_master_4k.mov -o $E/men-sit-alone_${V}_4K_mix.mp4 --crf 14 --max-mbps 50
for s in mix:IG 4K_mix:IG_4K; do a=${s%%:*}; b=${s##*:}
  ffmpeg -y -v error -i $E/men-sit-alone_${V}_${a}.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart $E/men-sit-alone_${V}_${b}.mp4; done
.venv/bin/python scripts/encode_master.py $E/men-sit-alone_${V}_master_1080.mov -o $P/men-sit-alone_${V}_phone.mp4 --phone
echo ENCODE_DONE
