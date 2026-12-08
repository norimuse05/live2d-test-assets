#!/usr/bin/env python3
"""最終合成: 本番レンダー + 正規化音声 + 5パネル動画 + 焼き込み字幕ASS
-> assets/ep01-assembled-v2.mp4 (1920x1080・30fps・600秒)
パネル位置: 右上 x=1420 (1920-460-40), y=40。"""
import json, os, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM = os.path.join(BASE, "assembly")
PANELS = json.load(open(os.path.join(ASM, "panels", "panels.json")))
OUT = os.path.join(BASE, "assets", "ep01-assembled-v2.mp4")

inputs = [os.path.join(BASE, "assets", "ep01-production-1080p.mp4"),
          os.path.join(ASM, "ep01-audio-norm.wav")]
for p in PANELS:
    inputs.append(p["file"])

filters = []
prev = "[0:v]"
for i, p in enumerate(PANELS):
    inp = i + 2
    s, e = p["start"], p["end"]
    filters.append(f"[{inp}:v]setpts=PTS+{s}/TB[pin{i}]")
    filters.append(f"{prev}[pin{i}]overlay=1420:40:enable='between(t,{s},{e})'[v{i}]")
    prev = f"[v{i}]"
ass = os.path.join(ASM, "ep01-subtitles-v2.ass").replace("'", "'\\''")
filters.append(f"{prev}subtitles='{ass}'[vout]")
fc = ";".join(filters)

cmd = ["ffmpeg", "-y", "-v", "error"]
for f in inputs:
    cmd += ["-i", f]
cmd += ["-filter_complex", fc,
        "-map", "[vout]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k",
        "-t", "600", OUT]
print(" ".join(cmd[:6]), "...")
subprocess.run(cmd, check=True)
print("wrote", OUT)
