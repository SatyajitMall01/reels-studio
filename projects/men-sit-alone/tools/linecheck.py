#!/usr/bin/env python3
"""Reel-local (men-sit-alone): find a horizontal line a render step added (p5g: a 3 px dark line, rows 444-447, in
every shot after 3 s, made by one grade run and not reproducible). Compares every 10th frame of a render with its
input: a row that stands out from its neighbours more in the output than in the input is flagged.
Usage: .venv/bin/python projects/men-sit-alone/tools/linecheck.py <input.mp4> <output.mp4>   (title band edges are designed)
"""
import subprocess, numpy as np, sys
W,H=1080,1920
def load(p, step=10):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf",f"select=not(mod(n\\,{step}))","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(np.float32)
R=load(sys.argv[1]); G=load(sys.argv[2]); n=min(len(R),len(G))
worst=0
for i in range(n):
    rr=R[i].mean(1); gg=G[i].mean(1)
    # a graded row that departs from its neighbours more than the raw does = a line
    dr=np.abs(rr[1:-1]-(rr[:-2]+rr[2:])/2); dg=np.abs(gg[1:-1]-(gg[:-2]+gg[2:])/2)
    ex=(dg-dr).max(); worst=max(worst,ex)
    if ex>6: print("frame",i*10,"row",int(np.argmax(dg-dr))+1,"excess %.1f"%ex)
print("worst row excess %.1f over %d sampled frames"%(worst,n))
