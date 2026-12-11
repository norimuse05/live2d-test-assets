#!/usr/bin/env python3
"""最終合成: build/ep02-main-silent.mp4 ＋ 正規化音声 ＋ 右上の窓（0.3秒フェード）＋ 字幕ASS
-> production/ep02/<OUTNAME>.mp4（既定 ep02-assembled-v1）
区間だけ書き出す: --from 秒 --to 秒（確認パック用。区間の外は切り捨て）"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build")
PLAN = json.load(open(os.path.join(BUILD, "plan-ep02.json")))
WINS = json.load(open(os.path.join(BUILD, "windows.json")))
FADE = 0.3

def render(out, t0=0.0, t1=None):
    t1 = PLAN["total"] if t1 is None else t1
    wins = [w for w in WINS if w["end"] > t0 and w["start"] < t1]
    inputs = [os.path.join(BUILD, "ep02-main-silent.mp4"), os.path.join(BUILD, "ep02-audio-norm.wav")] + \
             [os.path.join(REPO, w["file"]) for w in wins]
    fl, prev = [], "[0:v]"
    for i, w in enumerate(wins):
        s, e = w["start"], w["end"]; d = e - s
        # 窓が続けて出る所（前回し→後ろ回し）はフェードせずに切り替える（透けて見えるのを防ぐ）
        fin = "" if any(abs(o["end"] - s) < 0.05 for o in WINS) else f"fade=t=in:st=0:d={FADE}:alpha=1,"
        fout = "" if any(abs(o["start"] - e) < 0.05 for o in WINS) else f"fade=t=out:st={d - FADE:.3f}:d={FADE}:alpha=1,"
        fl.append(f"[{i + 2}:v]format=yuva420p,{fin}{fout}"
                  f"setpts=PTS-STARTPTS+{s}/TB[o{i}]")
        fl.append(f"{prev}[o{i}]overlay=1420:40:eof_action=pass:enable='between(t,{s},{e})'[v{i}]")
        prev = f"[v{i}]"
    ass = os.path.join(HERE, "ep02-subtitles.ass").replace("'", "'\\''")
    fl.append(f"{prev}subtitles='{ass}',trim={t0}:{t1},setpts=PTS-STARTPTS[vout]")
    fl.append(f"[1:a]atrim={t0}:{t1},asetpts=PTS-STARTPTS[aout]")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for f in inputs:
        cmd += ["-i", f]
    cmd += ["-filter_complex", ";".join(fl), "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("wrote", out)

if __name__ == "__main__":
    a = sys.argv
    if "--from" in a:
        t0, t1 = float(a[a.index("--from") + 1]), float(a[a.index("--to") + 1])
        render(a[a.index("--out") + 1], t0, t1)
    else:
        render(os.path.join(HERE, os.environ.get("OUTNAME", "ep02-assembled-v1") + ".mp4"))
