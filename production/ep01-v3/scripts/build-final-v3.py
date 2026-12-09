#!/usr/bin/env python3
"""最終合成: 本編レンダー（604秒・無音）＋正規化音声＋右上の重ね素材（パネル5・窓6、各0.3秒フェード）＋字幕ASS
-> production/ep01-v3/ep01-assembled-v3.mp4（1920x1080・30fps・604.000秒）"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build")
OV = json.load(open(os.path.join(BUILD, "overlays.json")))
NOWIN = "--no-windows" in sys.argv
if NOWIN:
    OV = [o for o in OV if o["kind"] != "window"]
NAME = os.environ.get("OUTNAME", "ep01-assembled-v3-2")  # v3-1 = 筋肉パネル v3.6 版。旧版は OUTNAME=ep01-assembled-v3 PANELS=v3
OUT = os.path.join(HERE, NAME + ("-nowindow" if NOWIN else "") + ".mp4")
# v3-2 から本編は Codex の深呼吸修正レンダー（深呼吸2区間に腕の開閉、他11区間は画素一致）。旧版は MAIN=retiming を指定
MAIN = (os.path.join(REPO, "reports/ep01-v3-retiming/ep01-v3-retimed-1080p-bg-v2.1-b.mp4") if os.environ.get("MAIN") == "retiming"
        else os.path.join(REPO, "reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4"))
FADE = 0.3
inputs = [MAIN, os.path.join(BUILD, "ep01-audio-norm-v3.wav")] + [o["file"] for o in OV]
fl, prev = [], "[0:v]"
for i, o in enumerate(OV):
    s, e = o["start"], o["end"]; d = e - s
    fl.append(f"[{i+2}:v]format=yuva420p,fade=t=in:st=0:d={FADE}:alpha=1,fade=t=out:st={d-FADE:.3f}:d={FADE}:alpha=1,"
              f"setpts=PTS-STARTPTS+{s}/TB[o{i}]")
    fl.append(f"{prev}[o{i}]overlay=1420:40:eof_action=pass:enable='between(t,{s},{e})'[v{i}]")
    prev = f"[v{i}]"
ass = os.path.join(HERE, "ep01-subtitles-v3.ass").replace("'", "'\\''")
fl.append(f"{prev}subtitles='{ass}'[vout]")
cmd = ["ffmpeg", "-y", "-v", "error"]
for f in inputs:
    cmd += ["-i", f]
cmd += ["-filter_complex", ";".join(fl), "-map", "[vout]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "604", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("wrote", OUT)
