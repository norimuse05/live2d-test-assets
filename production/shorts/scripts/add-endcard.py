#!/usr/bin/env python3
"""Shortsの最後3秒に本編への導線テロップを重ねる（2026-12-12 せい決定「続きは10分の本編で」）。
使い方: python3 add-endcard.py <入力.mp4> <出力.mp4>
位置は主役の正方形の下の方（y=1230〜1410）、字幕・タイトル・フッターと重ならない。0.25秒でフェードイン。"""
import os, subprocess, sys
src, out = sys.argv[1], sys.argv[2]
d = float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
t0 = max(0.0, d - 3.0)
def at(s): return f"0:{int(s // 60):02d}:{s % 60:05.2f}"
ass = out[:-4] + "-endcard.ass"
open(ass, "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: End1,Noto Sans CJK JP,84,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,18,0,8,40,40,1236,1
Style: End2,Noto Sans CJK JP,52,&H0000E6FF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,14,0,8,40,40,1352,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,{at(t0)},{at(d + 0.1)},End1,,0,0,0,,{{\\fad(250,0)}}続きは10分の本編で
Dialogue: 1,{at(t0)},{at(d + 0.1)},End2,,0,0,0,,{{\\fad(250,0)}}▼ 画面の下の文字を押してね
""")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"subtitles='{ass}'", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
os.remove(ass)
print("wrote", out, round(d, 2), "s, endcard from", round(t0, 2))
