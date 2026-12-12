#!/usr/bin/env python3
"""毎日Shorts（第2本目からの切り出し型）-> production/shorts/daily/<name>.mp4（1080x1920・30fps）
型は v5（主役の正方形を最初から最後まで1つ・上にタイトル・下に字幕・右下に大きいカウント）。
素材は第2本目の本編（全編PC描画 v2-3）の映像（build/ep02-main-silent.mp4、鏡映し済み）と正規化音声をそのまま使う。
使い方: python3 make-shorts-daily-ep02.py neck|shrug|arms|roll|tilt"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
B = os.path.join(REPO, "production/ep02/build")
PLAN = json.load(open(os.path.join(B, "plan-ep02.json")))
PRESETS = {
    # name: (出力名, T0, T1, crop x,y,w,h（1920x1080上）, タイトル, 2行目, 補足テロップ)
    "neck": ("20261214-neck-turn", 88.1, 138.4, (680, 30, 560, 560), "座ったまま 首を横に向ける", "向けて・止めて・戻す", "肩は正面のまま、痛くないところまで"),
    "shrug": ("20261215-shrug", 195.4, 250.1, (640, 30, 640, 640), "座ったまま 肩すくめ", "上げて、ストンと下ろす", None),
    "roll": ("20261222-shoulder-roll", 140.42, 191.9, (500, 20, 920, 920), "座ったまま 肩回し", "前に4回 → 後ろに4回", "痛い方は、小さく回して大丈夫"),
    "tilt": ("20261223-neck-tilt", 317.46, 366.0, (680, 30, 560, 560), "座ったまま 首を横に倒す", "倒して・止めて・戻す", "手で引っ張らず、痛くないところまで"),
    "arms": ("20261219-arms-side", 252.2, 307.0, (500, 20, 920, 920), "座ったまま 腕を横に上げる", "肩の高さまでで大丈夫", "痛い方は、上がるところまで"),
}
HERO_Y = 330

def ass_time(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def wrap(text, n=14):
    """1行 n 字まで。句読点の後で折り、無ければ n 字で折る"""
    lines = []
    while len(text) > n:
        cut = [i + 1 for i, ch in enumerate(text[:n + 1]) if ch in "、。"]
        k = cut[-1] if cut and cut[-1] >= n // 2 else n
        lines.append(text[:k]); text = text[k:]
    return lines + ([text] if text else [])

def main(key):
    name, T0, T1, (x, y, w, h), title, title2, note = PRESETS[key]
    DUR = round(T1 - T0, 3)
    ev = []
    for s in PLAN["subtitles"]:
        if T0 <= s["start"] < T1:
            lines = wrap(s["text"])
            for k in range(0, len(lines), 2):  # 2行ずつ、時間を文字数で按分
                part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
                tot = sum(len(l) for l in lines); a = s["start"] + (s["end"] - s["start"]) * n0 / tot
                b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                ev.append((a - T0, min(b, T1) - T0, "Sub", "\\N".join(part)))
    for d in PLAN["digits"]:
        if T0 <= d["start"] < T1:
            ev.append((d["start"] - T0, d["end"] - T0 - 0.1, "Digit", d["text"]))
    ev += [(0, DUR, "Title", title), (0, DUR, "Title2", title2), (0, DUR, "Foot", "セッちゃんのイス体操"),
           (0, DUR, "Foot2", "本編は 肩と首をゆっくり動かす10分")]
    if note:
        ev.append((0, DUR, "Note", note))
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Noto Sans CJK JP,96,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,8,30,30,80,1
Style: Title2,Noto Sans CJK JP,68,&H0000E6FF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,8,40,40,206,1
Style: Note,Noto Sans CJK JP,54,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,8,40,40,1430,1
Style: Digit,Noto Sans CJK JP,280,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,3,0,40,524,1
Style: Sub,Noto Sans CJK JP,76,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,6,0,8,40,40,1530,1
Style: Foot,Noto Sans CJK JP,64,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,2,40,40,120,1
Style: Foot2,Noto Sans CJK JP,52,&H0000E6FF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,40,40,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass = os.path.join(HERE, "build", f"{name}.ass"); os.makedirs(os.path.dirname(ass), exist_ok=True)
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{name}.mp4")); os.makedirs(os.path.dirname(out), exist_ok=True)
    fl = (f"[0:v]trim={T0}:{T1},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos[hero0];" + endcard.hero("[hero0]", "[hero]", DUR) + ";"
          f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v];"
          f"[1:a]atrim={T0}:{T1},asetpts=PTS-STARTPTS,afade=t=out:st={DUR - 0.4}:d=0.4[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(B, "ep02-main-silent.mp4"), "-i", os.path.join(B, "ep02-audio-norm.wav"),
                    "-filter_complex", fl, "-map", "[v]", "-map", "[a]", "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium",
                    "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s", len(ev), "events")

if __name__ == "__main__":
    main(sys.argv[1])
