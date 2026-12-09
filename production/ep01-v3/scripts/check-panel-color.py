#!/usr/bin/env python3
"""完成 MP4 のパネル枠（x1420-1880, y96-556）で、赤と青の画素数を各反復の時刻ごとに数える。
各反復の 開始直前(-0.1)・開始+0.25・ピーク・下げ中(lower+1)・次の開始直前 を見る。"""
import json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MP4 = sys.argv[1]
plan = json.load(open(os.path.join(HERE, "build", "plan-v3.json")))
def col(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", MP4, "-frames:v", "1", "-vf", "crop=460:460:1420:96",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(460, 460, 3).astype(int)
    sat = (f.max(2) - f.min(2)) > 90
    r = (sat & (f[..., 0] > f[..., 2] + 40)).sum(); b = (sat & (f[..., 2] > f[..., 0] + 40)).sum()
    return "R" if r > 3 * b and r > 200 else "B" if b > 3 * r and b > 200 else f"?({r}/{b})"
out = []
for g in plan["panels"]:
    for o in g["onsets"]:
        pts = [("pre", o - 0.1), ("+0.25", o + 0.25), ("peak", o + g["peak_offset"]), ("lower+1", o + g["lower_offset"] + 1), ("end-0.1", o + g["period"] - 0.1)]
        out.append((g["clip"] + ("-flip" if g["flipped"] else ""), o, " ".join(f"{k}:{col(t)}" for k, t in pts)))
for row in out: print(*row)
