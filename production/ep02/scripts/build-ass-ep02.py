#!/usr/bin/env python3
"""plan-ep02.json -> production/ep02/ep02-subtitles.ass（焼き込み用）
スタイルは第1本目 v3（production/ep01-v3/scripts/build-ass-v3.py）と同じ: 太いゴシック・白字＋黒縁・半透明帯、
種目名は上、注意は濃緑帯、首の補足テロップは字幕の上（NeckNote）、カウント数字は右下に大きく。"""
import json, os, importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
PLAN = json.load(open(os.path.join(HERE, "build", "plan-ep02.json")))
OUT = os.path.join(HERE, "ep02-subtitles.ass")
spec = importlib.util.spec_from_file_location("v2ass", os.path.join(REPO, "production/ep01-v2/scripts-v2/build-ass-v2.py"))
v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)

CAUTION = {"s01-cautions-02": "痛いところはお休み。気分が悪ければすぐ休む",
           "s01-cautions-03": "治療中の方は、お医者さんに相談してから",
           "s01-cautions-04": "ぐらぐらしないイスで。お水を近くに"}
BREAK = {
 "s06-arms-01": [["腕を、体の横からゆっくり上げます。", "肩の高さまでで大丈夫です。"], ["痛い方は、", "上がるところまでにしましょう。"]],
 "s07-neck-tilt-01": [["次は、首を左右にゆっくり倒します。"], ["耳を肩に少し近づけるくらいで、", "手で引っ張らず、"], ["痛くないところまでで大丈夫です。"]],
 "s12-closing-03": [["体操仲間の、ふし友のみなさん。"], ["よかったら、コメントに", "『やったよ』と教えてください。"], ["一言だけでも、うれしいです。"]],
 "s12-closing-04": [["次回は、膝をいたわる日。", "膝伸ばしと足首の10分です。"], ["月・水・金の朝7時、", "いつもの時間に会いましょう。"]],
}

def main():
    ev = []
    for s in PLAN["subtitles"]:
        text, t0, t1, lab = s["text"], s["start"], s["end"], s["label"]
        if lab in CAUTION:
            ev.append((t0, t1, "Caution", v2.esc(CAUTION[lab]))); continue
        if lab in BREAK:
            units = BREAK[lab]
            assert "".join("".join(u) for u in units) == text, lab
            parts = [(u, len("".join(u)) / len(text)) for u in units]
        else:
            parts = [(v2.wrap2(p), w) for p, w in v2.split_long(text)]
        t = t0
        for lines, w in parts:
            assert all(len(l) <= 20 for l in lines) and len(lines) <= 2, (lab, lines)
            pe = t + (t1 - t0) * w
            ev.append((t, pe, "Subtitle" if len(lines) == 2 else "Subtitle1", "\\N".join(v2.esc(l) for l in lines)))
            t = pe
    for t in PLAN["telops"]:
        ev.append((t["start"], t["end"], t["style"], v2.esc(t["text"])))
    for n in PLAN["notes"]:
        ev.append((n["start"], n["end"], "NeckNote", v2.esc(n["text"])))
    for d in PLAN["digits"]:
        ev.append((d["start"], d["end"], "CountDigit", d["text"]))
    ev.sort(key=lambda e: (e[0], e[2]))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Subtitle,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,4,2,0,2,80,80,60,1
Style: Subtitle1,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,4,2,0,2,80,80,{v2.SUB1_MARGINV},1
Style: ExerciseName,Noto Sans CJK JP,100,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,4,2,0,8,80,80,36,1
Style: Caution,Noto Sans CJK JP,64,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,4,2,0,2,120,120,{v2.CAUTION_MARGINV},1
Style: NeckNote,Noto Sans CJK JP,52,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,4,2,0,2,120,120,196,1
Style: CountDigit,Noto Sans CJK JP,200,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,10,0,3,0,44,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = [header] + [f"Dialogue: 0,{v2.ass_time(a)},{v2.ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev]
    open(OUT, "w").write("\n".join(out) + "\n")
    print(f"wrote {OUT}: {len(ev)} events")

if __name__ == "__main__":
    main()
