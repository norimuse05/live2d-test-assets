#!/usr/bin/env python3
"""assembly-plan.json から焼き込み用 .ass を生成する。
スタイル: 字幕(60px・半透明黒帯)／種目名(100px・濃緑帯)／注意喚起(64px・濃緑帯)／
カウント数字(200px・赤字＋白縁・右下固定)／「節」大文字(300px)
"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(BASE, "assembly-plan.json")
OUT = os.path.join(BASE, "assembly", "ep01-subtitles.ass")

def wrap2(text, limit=20):
    """テキストを最大2行（各行limit字以内）に折る。句読点の後で切るのを優先。
    句読点で両行ともlimit以内にできない場合は、後ろの行がlimit以内になる
    位置で硬く折る（len<=40なら両行ともlimit以内になる）。"""
    if len(text) <= limit:
        return [text]
    best = None
    for m in re.finditer(r"[、。]", text):
        i = m.end()
        if i <= limit and len(text) - i <= limit:
            if best is None or abs(i - len(text) / 2) < abs(best - len(text) / 2):
                best = i
    if best is not None:
        return [text[:best], text[best:]]
    cut = len(text) - limit
    if cut < 1:
        cut = limit
    if cut > limit:
        cut = limit
    return [text[:cut], text[cut:]]

def split_long(text):
    """文を40字以内の表示単位に割る。句点で文を区切って貪欲に束ね、
    40字超の文は硬く40字で切る。各単位は wrap2 で最大2行に折れる。"""
    if len(text) <= 40:
        return [(text, 1.0)]
    sents = []
    start = 0
    for m in re.finditer(r"。", text):
        sents.append(text[start:m.end()])
        start = m.end()
    if start < len(text):
        sents.append(text[start:])
    chunks = []
    cur = ""
    for s in sents:
        while len(s) > 40:
            chunks.append(s[:40])
            s = s[40:]
        if cur and len(cur) + len(s) > 40:
            chunks.append(cur)
            cur = s
        else:
            cur += s
    if cur:
        chunks.append(cur)
    return [(c, len(c) / len(text)) for c in chunks]

def ass_time(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def esc(s):
    return s.replace("{", "｛").replace("}", "｝")

def main():
    with open(PLAN) as f:
        plan = json.load(f)
    # 字幕イベントを時間順に展開（40字超は2分割）
    out_events = []
    for s in plan["subtitles"]:
        parts = split_long(s["text"])
        dur = s["end"] - s["start"]
        t = s["start"]
        for part, w in parts:
            pe = t + dur * w
            lines = wrap2(part)
            out_events.append((t, pe, "Subtitle", "\\N".join(esc(l) for l in lines)))
            t = pe

    # 種目名テロップ（EDL §4-2）
    names = [(90, "深呼吸"), (130, "首回し"), (170, "肩回し"), (210, "手首回し・グーパー"),
             (250, "腕上げ（前）"), (300, "肘の曲げ伸ばし"), (350, "足首パンプ"),
             (410, "膝の伸ばし"), (470, "かかと上げ・足踏み"), (520, "クールダウン")]
    for start, name in names:
        dur = max(3.0, len(name) / 4.0)
        out_events.append((start, start + dur, "ExerciseName", esc(name)))

    # 注意喚起テロップ（EDL §4-3）。各諸注意行の発話に同期
    cautions = [
        ("s01-cautions-02", "痛みがあるところは動かさない"),
        ("s01-cautions-03", "気分が悪くなったら、すぐにやめて休む"),
        ("s01-cautions-04", "治療中の方は、お医者さんに相談してから"),
        ("s01-cautions-05", "ぐらぐらしない、しっかりしたイスで"),
        ("s01-cautions-06", "お水を近くに置いてください"),
    ]
    sub_by_label = {s["label"]: s for s in plan["subtitles"]}
    for label, text in cautions:
        s = sub_by_label[label]
        out_events.append((s["start"], s["end"], "Caution", esc(text)))

    # 「節」の大文字（L0-04 = s00-opening-04 の発話中）
    s4 = sub_by_label["s00-opening-04"]
    out_events.append((s4["start"], s4["end"], "BigSetsu", "節"))

    # カウント数字（右下固定）
    for d in plan["digits"]:
        out_events.append((d["start"], d["end"], "CountDigit", esc(d["text"])))

    out_events.sort(key=lambda e: e[0])
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Subtitle,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,4,2,0,2,80,80,60,1
Style: ExerciseName,Noto Sans CJK JP,100,&H00FFFFFF,&H000000FF,&H00000000,&HFF2F4230,-1,0,0,0,100,100,0,0,4,2,0,8,80,80,36,1
Style: Caution,Noto Sans CJK JP,64,&H00FFFFFF,&H000000FF,&H00000000,&HFF2F4230,-1,0,0,0,100,100,0,0,4,2,0,2,120,120,190,1
Style: CountDigit,Noto Sans CJK JP,200,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,10,0,3,0,44,40,1
Style: BigSetsu,Noto Sans CJK JP,300,&H00FFFFFF,&H000000FF,&H002F4230,&H00000000,-1,0,0,0,100,100,0,0,1,8,0,8,0,0,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for start, end, style, text in out_events:
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{text}")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {OUT}: {len(out_events)} events")
    # 字幕の文字数チェック
    bad = []
    for s in plan["subtitles"]:
        for part, _ in split_long(s["text"]):
            for ln in wrap2(part):
                if len(ln) > 20:
                    bad.append((s["label"], ln))
    print("subtitle lines >20 chars:", bad if bad else "none")

if __name__ == "__main__":
    main()
