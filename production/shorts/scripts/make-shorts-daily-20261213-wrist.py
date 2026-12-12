#!/usr/bin/env python3
"""毎日Shorts 12/13「手首回し」（v5の型を手首へ。1080x1920・30fps）-> production/shorts/daily/20261213-wrist.mp4

以下はv5の説明（型は同じ）。違い: 素材は手首の見本レンダー、鏡映し（Shortsも鏡映し統一）、矢印は片手分のまま（両手の回る向きが対称とは限らないので複製しない）。

v1〜v4 の指摘（動きが小さい／自前矢印が汚い・窓が重複／見本は1つで常時表示／v4 はイマイチ）への対応:
- 動きの大きい「動かし方の見本」レンダー（reports/ep01-v3-zoom-windows/video/03_shoulders-clean-2048.mp4、
  肘の振幅を大きくした第1本目の窓素材）を、画面いっぱいの主役 1080x1080 として最初から最後まで1つだけ出す。
  横長の本編を小さく貼る構成はやめた（v4 では人物が画面の約1割で、回す動きが読めなかった）。
- 矢印は既存の窓矢印（overlays/03_shoulders-g1/g2-integrated.png）だけを、前回し・後ろ回しの区間に重ねる。新しく描かない。
- 向きは「前に回す」「後ろに回す」の大きい文字札で区間ごとに示す。カウント数字は見本の右下に大きく。
- 声は第1本目の完成音声（production/ep01-v3/build/ep01-audio-norm-v3.wav）の 193.2〜240.0秒をそのまま使う（切らない）。
- 向きは第1本目のまま（第1本目は鏡映し前の公開版なので反転しない）。"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
T0, T1 = 241.3, 282.7  # 2026-12-12: 282.8 だと次の行「指も、グーパー…」の頭0.05秒が入るので 282.7 に（v1 は 282.8）
DUR = round(T1 - T0, 3)
CLEAN = os.path.join(REPO, "reports/ep01-v3-zoom-windows/video/04_wrists_grip-clean-2048.mp4")  # ローカル秒 = 本編秒 − 242
OV = os.path.join(REPO, "reports/ep01-v3-zoom-windows/overlays/04_wrists_grip-g%d-integrated.png")
AUDIO = os.path.join(REPO, "production/ep01-v3/build/ep01-audio-norm-v3.wav")
PLAN = json.load(open(os.path.join(REPO, "production/ep01-v3/build/plan-v3.json")))
OUT = endcard.out_name(os.path.join(HERE, "daily", "20261213-wrist.mp4"))
ASS = os.path.join(HERE, "build", "shorts-wrist-20261213.ass")
CROP = (300, 200, 1448, 1448)   # 2048 上の切り出し（顔〜両手の先まで入る幅）
HERO_Y = 330
FRONT, BACK = (248.0, 264.0), (266.5, 282.5)

def t(x):  # 本編秒 -> Shorts 秒
    return round(x - T0, 3)

def ass_time(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def wrap(text, n=13):
    """1行13字まで、句読点の後で折る（2行まで）"""
    if len(text) <= n: return [text]
    best = None
    for i, ch in enumerate(text):
        if ch in "、。" and i + 1 <= n + 2 and len(text) - i - 1 <= n + 4:
            if best is None or abs(i + 1 - len(text) / 2) < abs(best - len(text) / 2): best = i + 1
    best = best or len(text) // 2
    return [text[:best], text[best:]]

def make_ass():
    ev = []
    for s in PLAN["subtitles"]:
        for text, a, b in s["units"]:
            if T0 <= a < T1:
                lines = wrap(text) if len(text) <= 28 else None
                if lines is None:  # 長い1文は句点で2画面に分ける
                    i = text.index("。") + 1; parts = [text[:i], text[i:]]
                    mid = a + (b - a) * len(parts[0]) / len(text)
                    ev.append((t(a), t(mid), "Sub", "\\N".join(wrap(parts[0]))))
                    ev.append((t(mid), t(b), "Sub", "\\N".join(wrap(parts[1]))))
                else:
                    ev.append((t(a), t(b), "Sub", "\\N".join(lines)))
    for d in PLAN["digits"]:
        if T0 <= d["start"] < T1:
            ev.append((t(d["start"]), t(d["end"]) - 0.1, "Digit", d["text"]))
    ev.append((t(FRONT[0] - 0.6), t(FRONT[1] + 0.4), "Dir", "右回り"))
    ev.append((t(BACK[0] - 0.6), t(BACK[1] + 0.4), "Dir", "左回り"))
    ev.append((0, DUR, "Title", "座ったまま 手首回し"))
    ev.append((0, DUR, "Title2", "右回り4回 → 左回り4回"))
    ev.append((0, DUR, "Foot", "セッちゃんのイス体操"))
    ev.append((0, DUR, "Foot2", "本編は 座ったまま全身10分"))
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Noto Sans CJK JP,112,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,8,40,40,70,1
Style: Title2,Noto Sans CJK JP,72,&H0000E6FF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,8,40,40,206,1
Style: Dir,Noto Sans CJK JP,84,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,3,14,0,7,44,40,362,1
Style: Digit,Noto Sans CJK JP,280,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,3,0,40,524,1
Style: Sub,Noto Sans CJK JP,76,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,8,40,40,1440,1
Style: Foot,Noto Sans CJK JP,64,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,40,40,120,1
Style: Foot2,Noto Sans CJK JP,52,&H0000E6FF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,40,40,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    os.makedirs(os.path.dirname(ASS), exist_ok=True)
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    open(ASS, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    return ev

def bold_arrows():
    """既存の窓矢印（片方の肘だけ・半透明・細い）を、形は変えずに太く不透明にし、反対の肘へ左右反転で複製する。
    新しい矢印は描かない。"""
    from PIL import Image, ImageFilter
    import numpy as np
    outs = []
    for g in (1, 2):
        im = Image.open(OV % g).convert("RGBA")
        a = np.asarray(im).astype(float)
        a[..., 3] = np.clip(a[..., 3] * 2.5, 0, 255)          # 不透明に
        im = Image.fromarray(a.astype(np.uint8), "RGBA").filter(ImageFilter.MaxFilter(7))  # 太く
        path = os.path.join(HERE, "build", f"arrow-wrist-g{g}-bold.png"); im.save(path); outs.append(path)
    return outs

def main():
    ev = make_ass()
    arrows = bold_arrows()
    x, y, w, h = CROP
    lead = round(242.0 - T0, 3)  # 見本レンダーは 242秒から。手前 0.8秒は最初のフレームで待つ
    f1a, f1b = t(FRONT[0]), t(FRONT[1]); b1a, b1b = t(BACK[0]), t(BACK[1])
    fl = (f"[0:v]tpad=start_mode=clone:start_duration={lead},trim=0:{DUR},setpts=PTS-STARTPTS[c];"
          f"[1:v]format=rgba[a1];[2:v]format=rgba[a2];"
          f"[c][a1]overlay=0:0:enable='between(t,{f1a},{f1b})'[c1];[c1][a2]overlay=0:0:enable='between(t,{b1a},{b1b})',"
          f"crop={w}:{h}:{x}:{y},hflip,scale=1080:1080:flags=lanczos[hero0];" + endcard.hero("[hero0]", "[hero]", DUR) + ";"
          f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},"
          f"subtitles='{ASS}',format=yuv420p[v];"
          f"[3:a]atrim={T0}:{T1},asetpts=PTS-STARTPTS[aout]")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", CLEAN, "-loop", "1", "-i", arrows[0], "-loop", "1", "-i", arrows[1],
                    "-i", AUDIO, "-filter_complex", fl, "-map", "[v]", "-map", "[aout]", "-t", str(endcard.total(DUR)),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
    endcard.finish(OUT, DUR)
    print("wrote", OUT, len(ev), "events")

if __name__ == "__main__":
    main()
