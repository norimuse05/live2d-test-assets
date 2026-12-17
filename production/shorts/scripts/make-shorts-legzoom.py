#!/usr/bin/env python3
"""足首・かかとShortsの作り直し（2026-12-15 せい決定「足首・かかとはネタが良いので拡大などして更新」、
work-orders/shorts-replace-20261215/addendum-ankle-heel.md）-> production/shorts/daily/<name>-zoom(-v3).mp4（1080x1920・30fps）

型: 主役の正方形（1080x1080, y=330）を上下2段にする。
  上段 1080x540 = セッちゃん正面の「ひざから下」を1.5倍（第1本目 v3-2 本編、鏡映し）
  下段 1080x540 = 横から見た足（筋肉パネル素材 production/ep01-v3/materials/ をひざ下で切り抜き）を、
                 本編と同じ周期・位相に合わせて毎回頭出し（build-overlays-v3.py と同じ合わせ方）
  ＋ 下段に大きい矢印（上げ＝赤↑、下げ＝青↓）、上段右に大きいカウント。
  heel は最後の足踏みだけ、下半身を大きく1枚で見せる。
音声は元の Shorts（-v3 ではない版、本編の同じ区間）から取る。
使い方: ENDCARD=3.5 python3 make-shorts-legzoom.py ankle|heel|heel-fix"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(REPO, "reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4")
MAT = os.path.join(REPO, "production/ep01-v3/materials")
PLAN = json.load(open(os.path.join(REPO, "production/ep01-v3/build/plan-v3.json")))
SUBS = [{"text": u[0], "start": u[1], "end": u[2]} for s in PLAN["subtitles"] for u in s["units"]]
BUILD = os.path.join(HERE, "build", "legzoom"); os.makedirs(BUILD, exist_ok=True)
FPS = 30
CLIPS = {"ankle-front": ("muscle-ankle-pump-front-v3.1.mp4", 5.0, 1.5, 2.5),  # (file, dur, peak, lower)
         "heel": ("muscle-heel-raise-v3.6.mp4", 6.0, 2.0, 3.0)}
ARROW_X = {"ankle-front": 300, "heel": 830}  # 下段での矢印の中心x（つま先の上／かかとの右）
PRESETS = {
    # name, T0, T1, 元の音声, タイトル, 2行目, 注記, 足踏み開始(None=なし)
    "ankle": ("20261217-ankle-pump-zoom", 378.9, 425.3, "20261217-ankle-pump.mp4", "冬の足首パンプ", "つま先 → かかと 各4回",
              "痛くないところまで、ゆっくり", None),
    "heel": ("20261218-heel-step-zoom", 496.9, 537.6, "20261218-heel-step.mp4", "かかと上げ と 足踏み", "かかと4回 → 足踏み",
             "イスの座面を持っても大丈夫", 522.0),
    # 2026-12-15 dot監査: 足踏みの「右・左」が足とずれる（00:30〜38）→ 足踏みを外し、かかと4回だけで終える
    "heel-fix": ("20261218-heel-zoom-fix", 496.9, 521.0, "20261218-heel-step.mp4", "座ったまま かかと上げ", "かかと 4回",
                 "イスの座面を持っても大丈夫", None),
}
# 2026-12-17 差し替え（work-orders/shorts-swap-20261217、決定 shorts-direction-20261216）: 締めv4（ENDCARD_STYLE=v4 ENDCARD_POS=low）。
# 冒頭はどちらも0.13秒目の「上げてー」から（変えない）。締めは無合図の反復を出さず、最後のコマで止めて延ばす。
# dot 2026-12-17（fix-order.md）: 最後のかかと／つま先が床に戻り切ったコマ（区間の終わり）で止める（DUR-0.7 で止めると接地の手前だった）
PRESETS["ankle-swap"] = ("20261217-ankle-pump-swap-fix",) + PRESETS["ankle"][1:]
PRESETS["heel-swap"] = ("20261218-heel-swap-fix", 496.9, 521.1) + PRESETS["heel-fix"][3:]  # 区間の終わりを0.1秒延ばし、横図のかかとが床に着いた静止のコマで止める
PROMISE = {"ankle-swap": "本編は 首・肩・腕まで一緒に", "heel-swap": "本編は 首・肩・腕まで一緒に"}
HERO_Y = 330
AUD0 = {"ankle": 373.5, "heel": 491.3, "heel-fix": 491.3, "ankle-swap": 373.5, "heel-swap": 491.3}  # 元の Shorts の頭（本編秒）

def ass_time(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

WRAP_FIX = {"次は反対に、つま先を床につけて、かかとを上げ下げします。": ["次は反対に、つま先を床につけて、", "かかとを上げ下げします。"]}  # dot 2026-12-17: 語の途中で改行しない

def wrap(text, n=14):
    if text in WRAP_FIX: return list(WRAP_FIX[text])
    lines = []
    while len(text) > n:
        cut = [i + 1 for i, ch in enumerate(text[:n + 1]) if ch in "、。"]
        k = cut[-1] if cut and cut[-1] >= n // 2 else n
        lines.append(text[:k]); text = text[k:]
    if lines and 0 < len(text) <= 2:  # 「す。」だけの行を作らない（dot監査 12/24）: 最後の2行を助詞の後で分け直す
        t = lines.pop() + text; ks = [i + 1 for i, ch in enumerate(t[:-3]) if ch in "はがをにもでと"]
        k = min(ks, key=lambda i: abs(i - len(t) / 2)) if ks else len(t) // 2
        lines.append(t[:k]); text = t[k:]
    return lines + ([text] if text else [])

def arrow(path, up, color):
    W, H = 200, 300; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(100, 10), (190, 120), (135, 120), (135, 290), (65, 290), (65, 120), (10, 120)]
    if not up: pts = [(x, H - y) for x, y in pts]
    d.polygon(pts, fill=(255, 255, 255, 255)); d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=14)
    inner = [(x + (100 - x) * 0.12, y + (H / 2 - y) * 0.08) for x, y in pts]
    d.polygon(inner, fill=color)
    im.save(path)

def run(args):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, check=True)

def panel_track(T0, T1, groups):
    """下段（1080x540）の横から見た足を、本編の周期どおりに T0〜T1 分並べた映像と、矢印の表示区間を返す"""
    pieces, arrows, cur = [], [], T0
    for g in groups:
        f, cdur, cpk, clo = CLIPS[g["clip"]]; per, pk, lo = g["period"], g["peak_offset"], g["lower_offset"]
        ons = [o for o in g["onsets"] if T0 <= o and o + per <= T1 + 0.01]
        if not ons: continue
        pieces.append(("still", f, ons[0] - cur))
        for o in ons:
            same = abs(cpk - pk) < 1e-6 and abs(clo - lo) < 1e-6 and cdur >= per - 1e-6
            pieces.append(("cycle", f, per, None if same else [(0, cpk, pk), (cpk, clo, lo - pk), (clo, cdur, per - lo)]))
            arrows.append((o - T0, o + lo - T0, "up", g["clip"])); arrows.append((o + lo - T0, o + per - T0, "down", g["clip"]))
            cur = o + per
        last = f
    pieces.append(("still", last, T1 - cur))
    ins, fl, labs = [], [], []
    for i, p in enumerate(pieces):
        ins += ["-i", os.path.join(MAT, p[1])]
        if p[0] == "still":
            fl.append(f"[{i}:v]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={p[2]:.3f},trim=0:{p[2]:.3f},setpts=PTS-STARTPTS[p{i}]")
        elif p[3] is None:
            fl.append(f"[{i}:v]trim=0:{p[2]},setpts=PTS-STARTPTS,fps={FPS}[p{i}]")
        else:
            sub = []
            for j, (a, b, d) in enumerate(p[3]):
                fl.append(f"[{i}:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{d/(b-a):.6f},fps={FPS}[p{i}_{j}]"); sub.append(f"[p{i}_{j}]")
            fl.append(f"{''.join(sub)}concat=n=3:v=1:a=0[p{i}]")
        labs.append(f"[p{i}]")
    fl.append(f"{''.join(labs)}concat=n={len(labs)}:v=1:a=0,crop=800:400:0:320,scale=1080:540:flags=lanczos,format=yuv420p[out]")
    out = os.path.join(BUILD, f"panel-{T0}-{T1}.mp4")
    run(ins + ["-filter_complex", ";".join(fl), "-map", "[out]", "-t", f"{T1 - T0:.3f}", "-c:v", "libx264", "-crf", "14", "-r", str(FPS), out])
    return out, arrows

def main(key):
    name, T0, T1, aud, title, title2, note, march = PRESETS[key]
    DUR = round(T1 - T0, 3); split_end = (march - T0) if march else DUR
    groups = [g for g in PLAN["panels"] if g["clip"] in CLIPS]
    ptrack, arrows = panel_track(T0, T0 + split_end, groups)
    SW = key in PROMISE
    if SW: arrows = [(a, min(b, DUR - 0.75), k, c) for a, b, k, c in arrows if a < DUR - 1.0]
    up, dn = os.path.join(BUILD, "arrow-up.png"), os.path.join(BUILD, "arrow-down.png")
    arrow(up, True, (0xE5, 0x39, 0x35, 255)); arrow(dn, False, (0x1E, 0x6F, 0xD9, 255))
    ev = []
    for s in SUBS:
        if T0 <= s["start"] < T1:
            lines = wrap(s["text"])
            for k in range(0, len(lines), 2):
                part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
                tot = sum(len(l) for l in lines); a = s["start"] + (s["end"] - s["start"]) * n0 / tot
                b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                ev.append((a - T0, min(b, T1) - T0, "Sub", "\\N".join(part)))
    # カウント: 種目ごとに1から（上げの頭〜その周期の終わり）
    cnt, prev = 0, None
    for a, b, kind, clip in arrows:
        if kind != "up": continue
        cnt = cnt + 1 if clip == prev else 1; prev = clip
        ev.append((a, a + (b - a) * 0 + [g for g in groups if g["clip"] == clip][0]["period"], "Digit", str(cnt)))
    lab = {"ankle-front": "つま先を上げる", "heel": "かかとを上げる"}
    seen = []
    for a, b, kind, clip in arrows:
        if kind == "up":
            st = [x for x in arrows if x[3] == clip]; g0, g1 = st[0][0], st[-1][1]
            if (g0, clip) not in seen: seen.append((g0, clip)); ev.append((max(0, g0 - 1.5), g1, "Side", f"横から見ると　{lab[clip]}"))
    if march: ev.append((split_end, DUR, "Side2", "最後は 足踏み"))
    ev += [(0, DUR, "Title", title), (0, DUR, "Title2", title2), (0, DUR, "Foot", "セッちゃんのイス体操"),
           (0, DUR, "Foot2", "本編は 座ったまま全身10分")]
    if note: ev.append((0, DUR, "Note", note))
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat')]
    # カウントは上段の右下（主役の正方形の真ん中の高さ）に
    hdr = hdr.replace("Style: Digit,Noto Sans CJK JP,280,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,3,0,40,524,1",
                      f"Style: Digit,Noto Sans CJK JP,260,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,9,0,40,{HERO_Y + 10},1")
    hdr += ("Style: Side,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,"
            f"{HERO_Y + 540 + 20},1\n"
            "Style: Side2,Noto Sans CJK JP,56,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,"
            f"{HERO_Y + 20},1\n")
    hdr += "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ass = os.path.join(BUILD, f"{name}.ass")
    ev = endcard.events(ev, DUR, promise=PROMISE.get(key)); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{name}.mp4"))
    # 上段: ひざから下（x 600〜1320 は鏡映しの帯の中で左右対称なので、切ってから反転すれば鏡映し）
    fl = [f"[0:v]trim={T0}:{T0 + split_end:.3f},setpts=PTS-STARTPTS,crop=600:300:660:680,hflip,scale=1080:540:flags=lanczos[top]",
          "[1:v]setpts=PTS-STARTPTS[bot]", "[top][bot]vstack[st0]"]
    lay = "[st0]"
    for i, (a, b, kind, clip) in enumerate(arrows):
        x = ARROW_X[clip] - 100; y = 540 + 120
        fl.append(f"{lay}[{3 if kind == 'up' else 4}:v]overlay={x}:{y}:enable='between(t,{a:.3f},{b - 0.04:.3f})'[st{i + 1}]"); lay = f"[st{i + 1}]"
    if march:
        fl.append(f"{lay}fps={FPS},format=yuv420p[sa]")
        fl.append(f"[0:v]trim={T0 + split_end - 0.3:.3f}:{T1},setpts=PTS-STARTPTS,crop=640:640:640:380,hflip,scale=1080:1080:flags=lanczos,fps={FPS},format=yuv420p[mb]")
        fl.append(f"[sa][mb]xfade=transition=fade:duration=0.3:offset={split_end - 0.3:.3f}[hero0]")
    else:
        fl.append(f"{lay}fps={FPS},format=yuv420p[hero0]")
    if SW: fl[-1] = fl[-1].replace("[hero0]", f",trim=0:{DUR:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={endcard.EXT + 0.4}[hero]")
    else: fl.append(endcard.hero("[hero0]", "[hero]", DUR))
    fl.append(f"color=c=0x4A3626:s=1080x1920:r={FPS}:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]")
    fl.append(f"[2:a]atrim={T0 - AUD0[key]:.3f}:{T0 - AUD0[key] + DUR:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={DUR - 0.4:.3f}:d=0.4[a]")
    run(["-i", SRC, "-i", ptrack, "-i", os.path.join(HERE, "daily", aud), "-loop", "1", "-i", up, "-loop", "1", "-i", dn,
         "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]", "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium",
         "-crf", "18", "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    main(sys.argv[1])
