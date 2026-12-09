#!/usr/bin/env python3
"""plan-v3.json から焼き込み用 ep01-subtitles-v3.ass を作る。
土台は v2 の build-ass-v2.py（スタイル・改行ルール・注意喚起の濃緑帯1本・1行字幕の高さ統一）。
v3 の追加: 首の新4行（手動改行1行を追加）、種目名「首の運動」、首の補足テロップ（NeckNote、字幕の上）、
キュー声の前半/後半の表示単位、カウント数字は回し系の声のカウント区間だけ。
文言の一致は build-plan-v3.py と本スクリプトの両方で assert する。"""
import json, os, importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
PLAN = json.load(open(os.path.join(HERE, "build", "plan-v3.json")))
OUT = os.path.join(HERE, "ep01-subtitles-v3.ass")

spec = importlib.util.spec_from_file_location("v2ass", os.path.join(REPO, "production/ep01-v2/scripts-v2/build-ass-v2.py"))
v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)
BREAK = dict(v2.BREAK_OVERRIDE)
del BREAK["s03-neck-01"]  # 旧文言
BREAK["s03-neck-01-v3"] = [["首をゆっくり動かします。"], ["後ろには倒さずに、", "前だけで、小さく動かしましょう。"]]
NECKNOTE_MARGINV = int(os.environ.get("NECKNOTE_MARGINV", 196))

def main():
    ev = []
    caution_labels = {"s01-cautions-%02d" % i for i in range(2, 7)}
    by_label = {}
    for s in PLAN["subtitles"]:
        by_label.setdefault(s["label"], s)
        if s["label"] in caution_labels:
            continue
        if len(s["units"]) == 1:
            text, t0, t1 = s["units"][0]
            if s["label"] in BREAK:
                units = BREAK[s["label"]]
                assert "".join("".join(u) for u in units) == text, s["label"]
                parts = [(u, len("".join(u)) / len(text)) for u in units]
            else:
                parts = [(v2.wrap2(p), w) for p, w in v2.split_long(text)]
            t = t0
            for lines, w in parts:
                assert all(len(l) <= 20 for l in lines) and len(lines) <= 2, (s["label"], lines)
                pe = t + (t1 - t0) * w
                ev.append((t, pe, "Subtitle" if len(lines) == 2 else "Subtitle1", "\\N".join(v2.esc(l) for l in lines)))
                t = pe
        else:
            for text, t0, t1 in s["units"]:
                ev.append((t0, t1, "Subtitle1", v2.esc(text)))
    cautions = [("s01-cautions-02", "痛みがあるところは動かさない"),
                ("s01-cautions-03", "気分が悪くなったら、すぐにやめて休む"),
                ("s01-cautions-04", "治療中の方は、お医者さんに相談してから"),
                ("s01-cautions-05", "ぐらぐらしない、しっかりしたイスで"),
                ("s01-cautions-06", "お水を近くに置いてください")]
    for lab, text in cautions:
        _, t0, t1 = by_label[lab]["units"][0]
        ev.append((t0, t1, "Caution", v2.esc(text)))
    _, t0, t1 = by_label["s00-opening-04"]["units"][0]
    ev.append((t0, t1, "BigSetsu", "節"))
    for t in PLAN["telops"]:
        ev.append((t["start"], t["end"], t["style"], v2.esc(t["text"])))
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
Style: NeckNote,Noto Sans CJK JP,52,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,4,2,0,2,120,120,{NECKNOTE_MARGINV},1
Style: CountDigit,Noto Sans CJK JP,200,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,10,0,3,0,44,40,1
Style: BigSetsu,Noto Sans CJK JP,300,&H00FFFFFF,&H000000FF,&H002F4230,&H00000000,-1,0,0,0,100,100,0,0,1,8,0,8,0,0,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = [header] + [f"Dialogue: 0,{v2.ass_time(a)},{v2.ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev]
    open(OUT, "w").write("\n".join(out) + "\n")
    print(f"wrote {OUT}: {len(ev)} events")

if __name__ == "__main__":
    main()
