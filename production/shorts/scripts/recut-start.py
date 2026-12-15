#!/usr/bin/env python3
"""冒頭の静止を切って作り直す（2026-12-15 work-orders/shorts-closing-fix-20261215 §2、dot深掘りで冒頭0〜3秒がほぼ静止の2本）。
元の予約版（-v3 / -fix-v3）から主役の正方形（y=330〜1410、字幕・題字が乗らない所）と音声をそのまま切り出し、
最初の説明の一文（静止）を外して、動きの合図から始める。字幕は元の build/<name>.ass をずらして使い、締め（ENDCARD）は付け直す。
  neck-tilt: 12/23 20:00 首を横に倒す（sWPTJJxi-4I）。説明 0〜9.5秒（安全の注意は補足テロップに常時出ている）を外し「右へ倒して」から
  march    : 12/26 07:30 足踏み（0NB3GkIve9g、-fix-v3 の掛け声修正版がもと）。説明 0〜5.1秒を外し「右、」から
使い方: ENDCARD=3.5 python3 recut-start.py neck-tilt|march|twist"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESETS = {  # 元ファイル, 元のass, 元の尺（締めの前）, 切る秒, 出力名
    "neck-tilt": ("20261223-neck-tilt-v3.mp4", "20261223-neck-tilt.ass", 366.0 - 317.46, 327.0 - 317.46, "20261223-neck-tilt-start"),
    "march": ("20261226-march-fix-v3.mp4", "20261226-march.ass", 399.25 - 361.9, 367.0 - 361.9, "20261226-march-start"),
    # 2026-12-15 せい「よい」: 12/21 20:00 ひねりも同じやり方で。説明 0〜16秒を外し「右へひねって」から。
    # 外した説明のうち安全の2つ（息は止めずに・膝は内側に倒さない）は、主役の左上に札で最初の8秒出す（お尻の注意は補足テロップに常時）
    "twist": ("20261221-trunk-twist-v3.mp4", "20261221-trunk-twist.ass", 59.566667 - 3.5, 15.8, "20261221-trunk-twist-start"),
}
EXTRA = {"twist": [(0, 8.0, "Side2", "息は止めずに\\N膝は内側に倒さない")]}
HERO_Y = 330
STATIC = ("Title", "Title2", "Foot", "Foot2", "Note")

def t2s(t): h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
def s2t(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def main(key):
    src, ass0, D0, cut, name = PRESETS[key]
    src = os.path.join(HERE, "daily", src); DUR = round(D0 - cut, 3)
    txt = open(os.path.join(HERE, "build", ass0)).read()
    hdr, body = txt.split("[Events]", 1)
    hdr = "\n".join(l for l in hdr.split("\n") if not l.startswith("Style: End")) + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ev = []
    for l in body.split("\n"):
        m = re.match(r"Dialogue: 0,([^,]+),([^,]+),([^,]+),,0,0,0,,(.*)", l)
        if not m: continue
        a, b, st, tx = t2s(m[1]), t2s(m[2]), m[3], m[4]
        if st.startswith("End"): continue
        if st in STATIC: ev.append((0, DUR, st, tx)); continue
        if b <= cut + 0.05 or a >= D0: continue
        ev.append((max(0, a - cut), min(b, D0) - cut, st, tx))
    if key in EXTRA:
        ev += EXTRA[key]
        hdr = hdr.replace("[Events]", "Style: Side2,Noto Sans CJK JP,56,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,350,1\n\n[Events]", 1)
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    ass = os.path.join(HERE, "build", f"{name}.ass")
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{s2t(a)},{s2t(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{name}.mp4"))
    fl = (f"[0:v]trim={cut}:{D0},setpts=PTS-STARTPTS,crop=1080:1080:0:{HERO_Y},fps=30[hero0];" + endcard.hero("[hero0]", "[hero]", DUR) + ";"
          f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v];"
          f"[0:a]atrim={cut}:{D0},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={DUR - 0.4:.3f}:d=0.4[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex", fl, "-map", "[v]", "-map", "[a]", "-t", str(endcard.total(DUR)),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    main(sys.argv[1])
