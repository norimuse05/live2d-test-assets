#!/usr/bin/env python3
"""毎日Shorts（第1本目からの切り出し型）-> production/shorts/daily/<name>.mp4（1080x1920・30fps）
型は v5（主役の正方形を最初から最後まで1つ・上にタイトル・下に字幕・右下に大きいカウント）。
素材は第1本目 v3-2 の本編映像（字幕なし、reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4）と正規化音声。
第1本目は鏡映し前なので、背景が左右対称な帯 x=520〜1400 だけ水平反転して人物を鏡映しにする（第2本目 v1 と同じ方法）。
使い方: python3 make-shorts-daily-ep01.py knee|ankle|heel-step|breath"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(REPO, "reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4")
AUD = os.path.join(REPO, "production/ep01-v3/build/ep01-audio-norm-v3.wav")
PLAN = json.load(open(os.path.join(REPO, "production/ep01-v3/build/plan-v3.json")))
SUBS = [{"text": u[0], "start": u[1], "end": u[2]} for s in PLAN["subtitles"] for u in s["units"]]
PRESETS = {
    "knee": ("20261216-knee", 431.2, 485.6, (480, 110, 960, 960), "座ったまま 膝伸ばし", "右3回 → 左3回", "膝の裏が痛い方は、伸ばし切らなくて大丈夫"),
    "ankle": ("20261217-ankle-pump", 373.5, 425.3, (480, 110, 960, 960), "冬の足首パンプ", "つま先 → かかと 各4回", "痛くないところまで、ゆっくり"),
    "heel-step": ("20261218-heel-step", 491.3, 537.6, (480, 110, 960, 960), "かかと上げ と 足踏み", "座ったまま、足をしっかり", "イスの座面を持っても大丈夫"),
    "breath": ("20261220-breath", 99.1, 134.0, (440, 0, 1040, 1040), "寝る前に 深呼吸3回", "鼻から吸って、口から吐く", None),
}
HERO_Y = 330
# 途中から鏡映し帯を使わず元映像のまま切り抜く（Shorts内の秒: 鏡映しの終わり, 元映像の使い始め, 切り抜き）。
# 膝の左区間は伸ばした足先が x≈1630 まで出て反転帯の外にはみ出すため（2026-12-15 監査 verification.md §2）。
# 元映像は28.5〜29.0秒で左向き→右向きに座り直すので、その0.5秒は29.0秒のコマで止めて向きの往復を見せない
SPLIT = {"knee": (28.5, 29.0, (700, 110, 960, 960))}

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
    for s in SUBS:
        if T0 <= s["start"] < T1:
            lines = wrap(s["text"])
            for k in range(0, len(lines), 2):  # 2行ずつ、時間を文字数で按分
                part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
                tot = sum(len(l) for l in lines); a = s["start"] + (s["end"] - s["start"]) * n0 / tot
                b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                ev.append((a - T0, min(b, T1) - T0, "Sub", "\\N".join(part)))
    ev += [(0, DUR, "Title", title), (0, DUR, "Title2", title2), (0, DUR, "Foot", "セッちゃんのイス体操"),
           (0, DUR, "Foot2", "本編は 座ったまま全身10分")]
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
    if key in SPLIT:
        S, S2, (x2, y2, w2, h2) = SPLIT[key]; TS = round(T0 + S, 3); TS2 = round(T0 + S2, 3)
        heroes = (f"[0:v]split[v1][v2];[v1]trim={T0}:{TS},setpts=PTS-STARTPTS,split[p][q];[q]crop=880:1080:520:0,hflip[f];"
                  f"[p][f]overlay=520:0,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos[ha];"
                  f"[v2]trim={TS2}:{T1},setpts=PTS-STARTPTS,tpad=start_duration={S2 - S:.3f}:start_mode=clone,crop={w2}:{h2}:{x2}:{y2},scale=1080:1080:flags=lanczos[hb];[ha][hb]concat=n=2:v=1:a=0[hero0];")
    else:
        heroes = f"[0:v]trim={T0}:{T1},setpts=PTS-STARTPTS,split[p][q];[q]crop=880:1080:520:0,hflip[f];[p][f]overlay=520:0,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos[hero0];"
    fl = (heroes + endcard.hero("[hero0]", "[hero]", DUR) + ";"
          f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v];"
          f"[1:a]atrim={T0}:{T1},asetpts=PTS-STARTPTS,afade=t=out:st={DUR - 0.4}:d=0.4[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-i", AUD,
                    "-filter_complex", fl, "-map", "[v]", "-map", "[a]", "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium",
                    "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s", len(ev), "events")

if __name__ == "__main__":
    main(sys.argv[1])
