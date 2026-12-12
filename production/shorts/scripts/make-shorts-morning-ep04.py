#!/usr/bin/env python3
"""朝枠Shorts（第4本目 v1-1 からの切り出し、2026-12-21〜27週）-> production/shorts/daily/<name>.mp4（1080x1920・30fps）
型は v5（主役の正方形・上にタイトル・下に字幕）。第4本目はPC描画で鏡映し済みなので反転しない。
素材: 第4本目 v1-1 の字幕なし本編映像と正規化音声（production/ep03/scripts/build-ep.py ep04 を VER=v1-1 で走らせた中間物。
既定は /tmp/build-cache/ep04b/、別の場所なら EP04_BUILD=<dir>）。時刻は production/ep04/build/plan.json と同じ。
区間を複数つなぐ場合は 0.3秒のクロスフェード（映像・音声とも）。
使い方: ENDCARD=3.5 python3 make-shorts-morning-ep04.py curtain|march"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.environ.get("EP04_BUILD", "/tmp/build-cache/ep04b")
SRC = os.path.join(BUILD, "ep04-main-silent.mp4"); AUD = os.path.join(BUILD, "ep04-audio-norm.wav")
PLAN = json.load(open(os.path.join(REPO, "production/ep04/build/plan.json")))
SUBS = PLAN["subtitles"]
XF = 0.3
PRESETS = {
    # 小話「カーテン」＋足首（つま先の上げ下げ）1回。足首の説明の行から入る
    "curtain": ("20261224-curtain-ankle", [(147.6, 172.6), (89.3, 100.8)], (480, 110, 960, 960),
                "セッちゃんの朝", "最後に 足首を1回", None),
    # 足踏み 32歩（1セット目のみ）
    "march": ("20261226-march", [(361.9, 399.25)], (480, 110, 960, 960),
              "朝の 座ったまま足踏み", "右、左 で 32歩", "イスの座面を持っても大丈夫"),
}
HERO_Y = 330

def ass_time(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def wrap(text, n=14):
    lines = []
    while len(text) > n:
        cut = [i + 1 for i, ch in enumerate(text[:n + 1]) if ch in "、。"]
        k = cut[-1] if cut and cut[-1] >= n // 2 else n
        lines.append(text[:k]); text = text[k:]
    return lines + ([text] if text else [])

def main(key):
    name, segs, (x, y, w, h), title, title2, note = PRESETS[key]
    ev = []; off = 0.0; offs = []
    for i, (t0, t1) in enumerate(segs):
        offs.append(off)
        for s in SUBS:
            if t0 <= s["start"] < t1 - 0.15:
                lines = wrap(s["text"]); tot = sum(len(l) for l in lines)
                for k in range(0, len(lines), 2):
                    part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
                    a = s["start"] + (s["end"] - s["start"]) * n0 / tot; b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                    ev.append((a - t0 + off, min(b, t1) - t0 + off, "Sub", "\\N".join(part)))
        off += (t1 - t0) - (XF if i < len(segs) - 1 else 0)
    DUR = round(off, 3)
    ev += [(0, DUR, "Title", title), (0, DUR, "Title2", title2), (0, DUR, "Foot", "セッちゃんのイス体操"),
           (0, DUR, "Foot2", "本編は 朝起きてすぐ10分")]
    if note: ev.append((0, DUR, "Note", note))
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat') ] + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ass = os.path.join(HERE, "build", f"{name}.ass"); os.makedirs(os.path.dirname(ass), exist_ok=True)
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{name}.mp4"))
    fl = []; inputs = []
    for i, (t0, t1) in enumerate(segs):
        fl.append(f"[{2*i}:v]trim=0:{t1 - t0:.3f},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos[v{i}]")
        fl.append(f"[{2*i+1}:a]atrim=0:{t1 - t0:.3f},asetpts=PTS-STARTPTS[a{i}]")
        inputs += ["-ss", str(t0), "-t", f"{t1 - t0 + 0.5:.3f}", "-i", SRC, "-ss", str(t0), "-t", f"{t1 - t0 + 0.5:.3f}", "-i", AUD]
    vl, al = "[v0]", "[a0]"
    for i in range(1, len(segs)):
        fl.append(f"{vl}[v{i}]xfade=transition=fade:duration={XF}:offset={offs[i]:.3f}[vx{i}]")
        fl.append(f"{al}[a{i}]acrossfade=d={XF}[ax{i}]"); vl, al = f"[vx{i}]", f"[ax{i}]"
    fl.append(f"{vl}null[hero0]"); fl.append(endcard.hero("[hero0]", "[hero]", DUR))
    fl.append(f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]")
    fl.append(f"{al}afade=t=out:st={DUR - 0.4}:d=0.4[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fl),
                    "-map", "[v]", "-map", "[a]", "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium",
                    "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s", len(ev), "events")

if __name__ == "__main__":
    main(sys.argv[1])
