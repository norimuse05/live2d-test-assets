#!/usr/bin/env python3
"""Shorts 12/17 12:00 デスク向け（座ったまま背伸び＋首の横倒し）-> production/shorts/daily/20261217-desk-stretch-neck.mp4
型は v5（主役の正方形1つ・上にタイトル・下に字幕・右下に大きいカウント）。
映像: 待機 reports/ep03-motion/idle-loop-8s、背伸び reports/ep04-motion/backstretch-9s（上げ4・保持1・戻り4）、
首の横倒し reports/ep02-motion/08-idle-neck-shrug/neck-tilt-40s の頭20秒（右10秒→左10秒、まばたき入り）。全部PC描画・鏡映し済み。
声: production/shorts/voice-desk-20261217/desk-01..09（ノリTTS）。背伸びの掛け声は1ファイルを無音で3つに割り、動きの段に合わせて置く。"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
V = os.path.join(HERE, "voice-desk-20261217")
IDLE = os.path.join(REPO, "reports/ep03-motion/video/idle-loop-8s-1080p.mp4")
BS = os.path.join(REPO, "reports/ep04-motion/video/backstretch-9s-1080p.mp4")
NT = os.path.join(REPO, "reports/ep02-motion/08-idle-neck-shrug/neck-tilt-40s-1080p.mp4")
NAME = os.environ.get("NAME", "20261217-desk-stretch-neck")
CROP = (640, 20, 640, 640)
HERO_Y = 330
# 掛け声の割り（silencedetect -35dB: 0.67-0.91 / 1.45-1.55 の無音で区切る）
CUE = [(0.0, 0.79, "伸ばしてー、"), (0.79, 1.50, "そのまま、"), (1.50, 2.40, "下ろしてー。")]
CUE_AT = [0.2, 3.7, 4.9]  # 9秒周期内（上げ0-4、保持4-5、戻り5-9）

# 映像の並び（src, 秒）
CROP_NECK = (700, 20, 520, 520)  # 首は寄りで見せる（首の説明の頭で切り替え）
# 2026-12-12 締めの一言（声）を足しても60秒以内に収まるよう、間を詰めた（v3 の元。v1 は 7.7/7.3/4.5）
video = [(IDLE, 7.5, CROP), (BS, 9.0, CROP), (BS, 9.0, CROP), (IDLE, 7.0, CROP_NECK), (NT, 20.0, CROP_NECK), (IDLE, 4.1, CROP_NECK)]
T_BS, T_NT = 7.5, 32.5
DUR = sum(v[1] for v in video)
# 音声（ファイル, 開始, 区間a, 区間b, 字幕）
aud = [("desk-01-opening", 0.4, None, None, "お仕事や家事の合間に、座ったまま、ひと伸びしましょう。"),
       ("desk-02-stretch-intro", 4.7, None, None, "両手を上に、ゆっくり伸ばします。")]
for k in range(2):
    for (a, b, tx), at in zip(CUE, CUE_AT):
        aud.append(("desk-03-stretch-cue", T_BS + 9 * k + at, a, b, tx))
aud.append(("desk-04-neck-intro", 25.8, None, None, "次は首。耳を肩に少し近づけるくらいで、手で引っ張らず、痛くないところまで。"))
for base, side in ((T_NT, "desk-05-neck-r"), (T_NT + 10, "desk-08-neck-l")):
    aud += [(side, base, None, None, "右へ倒して。" if side.endswith("r") else "左へ倒して。"),
            ("desk-06-neck-hold", base + 3.1, None, None, "そのまま。"),
            ("desk-07-neck-return", base + 7.2, None, None, "戻します。")]
aud.append(("desk-09-closing", T_NT + 20.4, None, None, "はい、すっきり。無理せんでええよ、できた分だけ。"))

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

def ass_time(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def wrap(text, n=14):
    """1行 n 字まで（残りが3字以下なら n+3 まで延ばして、うしろに半端を残さない）"""
    lines = []
    while len(text) > n:
        if len(text) <= n + 3:
            break
        cut = [i + 1 for i, ch in enumerate(text[:n + 1]) if ch in "、。"]
        k = cut[-1] if cut and cut[-1] >= n // 2 else n
        lines.append(text[:k]); text = text[k:]
    return lines + ([text] if text else [])

def main():
    ev = []
    for f, st, a, b, tx in aud:
        d = (b - a) if a is not None else dur(os.path.join(V, f + ".wav"))
        if f == "desk-03-stretch-cue":  # 掛け声は次の段まで出しておく
            d = max(d, 1.2)
        lines = wrap(tx); tot = sum(len(l) for l in lines)
        for k in range(0, len(lines), 2):
            part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
            ev.append((st + d * n0 / tot, st + d * n1 / tot + (0.3 if n1 == tot else 0), "Sub", "\\N".join(part)))
    for k in range(2):
        ev.append((T_BS + 9 * k + 0.2, T_BS + 9 * k + 8.8, "Digit", str(k + 1)))
    ev.append((T_NT + 0.1, T_NT + 9.8, "Digit", "右")); ev.append((T_NT + 10.1, T_NT + 19.8, "Digit", "左"))
    ev += [(0, DUR, "Title", "座ったまま 背伸び＆首ほぐし"), (0, DUR, "Title2", "仕事・家事の合間に"),
           (25.8, T_NT + 20.0, "Note", "手で引っ張らず、痛くないところまで"),
           (0, DUR, "Foot", "セッちゃんのイス体操"), (0, DUR, "Foot2", "本編は 月・水・金の朝7時")]
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Noto Sans CJK JP,88,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,8,30,30,80,1
Style: Title2,Noto Sans CJK JP,68,&H0000E6FF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,8,40,40,206,1
Style: Note,Noto Sans CJK JP,54,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,8,40,40,1430,1
Style: Digit,Noto Sans CJK JP,240,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,3,0,40,524,1
Style: Sub,Noto Sans CJK JP,76,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,8,40,40,1530,1
Style: Foot,Noto Sans CJK JP,64,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,40,40,120,1
Style: Foot2,Noto Sans CJK JP,52,&H0000E6FF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,40,40,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass = os.path.join(HERE, "build", f"{NAME}.ass"); os.makedirs(os.path.dirname(ass), exist_ok=True)
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    inp, fl = [], []
    for i, (src, d, (x, y, w, h)) in enumerate(video):
        inp += (["-stream_loop", "-1"] if src == IDLE else []) + ["-i", src]
        fl.append(f"[{i}:v]trim=0:{d},setpts=PTS-STARTPTS,fps=30,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos,setsar=1[v{i}]")
    n = len(video)
    fl.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[hero0];" + endcard.hero("[hero0]", "[hero]", DUR))
    fl.append(f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]")
    labs = []
    for j, (f, st, a, b, tx) in enumerate(aud):
        inp += ["-i", os.path.join(V, f + ".wav")]; k = n + j; ms = int(round(st * 1000))
        tr = f"atrim={a}:{b},asetpts=PTS-STARTPTS," if a is not None else ""
        fl.append(f"[{k}:a]{tr}aresample=48000,aformat=channel_layouts=mono,adelay={ms}[a{j}]"); labs.append(f"[a{j}]")
    fl.append("".join(labs) + f"amix=inputs={len(labs)}:normalize=0,apad,atrim=0:{DUR},loudnorm=I=-16:TP=-1.5:LRA=11,"
              f"aresample=48000" + ("" if (os.environ.get("NOFADE") or endcard.EXT) else f",afade=t=out:st={DUR - 0.4}:d=0.4") + "[a]")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{NAME}.mp4"))
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                    "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    main()
