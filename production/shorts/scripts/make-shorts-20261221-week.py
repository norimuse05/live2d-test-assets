#!/usr/bin/env python3
"""12/21〜27週の単体完結Shorts（新しい1行の声＋本編の区間）と自己紹介 -> production/shorts/daily/<name>.mp4（1080x1920・30fps）
型は v5（make-shorts-morning-ep04.py と同じ見た目）。本編の区間は第3本目 v1・第4本目 v1-1 の字幕なし中間物から（鏡映し済み）。
  既定 /tmp/build-cache/ep03・ep04b（別の場所なら EP03_BUILD / EP04_BUILD）。時刻は production/<ep>/build/plan.json と同じ。
新しい声（ノリのTTS 04f549d）は本編の冒頭の待機の映像に重ねる。区間どうしは0.3秒のクロスフェード。
使い方: ENDCARD=3.5 python3 make-shorts-20261221-week.py twist1221|stretch1222|tv1224|shrug1227|grip1225|socks1226|selfintro"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
B = {"ep03": os.environ.get("EP03_BUILD", "/tmp/build-cache/ep03"), "ep04": os.environ.get("EP04_BUILD", "/tmp/build-cache/ep04b"),
     "ep05": os.environ.get("EP05_BUILD", "/tmp/build-cache/ep05")}  # 第5本目は v1
SRC = {e: (os.path.join(B[e], f"{e}-main-silent.mp4"), os.path.join(B[e], f"{e}-audio-norm.wav")) for e in B}
SUBS = {e: json.load(open(os.path.join(REPO, f"production/{e}/build/plan.json")))["subtitles"] for e in B}
V1 = os.path.join(HERE, "voice-20261221"); VS = os.path.join(HERE, "voice-selfintro")
XF, GAP = 0.3, 0.5
# 区間: ("ep", 回, t0, t1) / ("say", 回, 待機の映像の頭, [(声, 字幕), ...])
PRESETS = {
    "stretch1222": ("20261222-morning-stretch-breath", (440, 0, 1040, 1040), "起きたら 背伸びと深呼吸", "背伸び3回 → 深呼吸1回",
                    "肩が痛い方は、上がるところまで", "本編は 朝起きてすぐ10分",
                    [("say", "ep04", 2.0, [(f"{V1}/intro-1222.wav", "起きたら、まずイスに座って、背伸びと深呼吸をしましょう。")]),
                     ("ep", "ep04", 253.95, 287.35), ("ep", "ep04", 57.2, 67.6)]),
    "tv1224": ("20261224-tv-ankle-heel", (480, 110, 960, 960), "テレビを見ながら 足首", "つま先 → かかと 各3回",
               "イスの座面を持っても大丈夫", "本編は 膝をいたわる10分",
               [("say", "ep03", 2.0, [(f"{V1}/intro-1224tv.wav", "テレビを見ながら、足首を動かしましょう。")]),
                ("ep", "ep03", 101.6, 122.4), ("ep", "ep03", 381.2, 405.85)]),
    "shrug1227": ("20261227-morning-shrug-breath", (480, 110, 960, 960), "寒い朝の 肩すくめ", "4回 → 深呼吸1回",
                  None, "本編は 朝起きてすぐ10分",
                  [("say", "ep04", 2.0, [(f"{V1}/intro-1227.wav", "寒い朝は、肩に力が入りがちです。肩を上げて、ストンと下ろしましょう。")]),
                   ("ep", "ep04", 460.7, 484.9), ("ep", "ep04", 57.2, 67.6)]),
    "twist1221": ("20261221-trunk-twist", (610, 40, 700, 700), "座ったまま 体のひねり", "右・左 交互に", "お尻はイスにつけたまま", "本編は 腰まわりをゆっくり10分",
                  [("ep", "ep05", 273.1, 329.15)]),
    "grip1225": ("20261225-grip-wrist", (480, 110, 960, 960), "座ったまま グーパー", "開いて握る → 手首を右・左", None, "本編は 朝起きてすぐ10分",
                 [("ep", "ep04", 176.6, 231.6)]),
    "socks1226": ("20261226-socks-ankle", (480, 110, 960, 960), "セッちゃんの靴下", "最後に 足首を1回", None, "本編は 膝をいたわる10分",
                  [("ep", "ep03", 159.3, 189.5), ("ep", "ep03", 101.6, 112.4)]),
    "selfintro": ("20261227-self-intro", (480, 110, 960, 960), "はじめまして", "セッちゃんです", None, "月・水・金の朝7時に 10分のイス体操",
                  [("say", "ep04", 2.0, [(f"{VS}/self-01.wav", "はじめまして。セッちゃんです。"),
                                         (f"{VS}/self-02.wav", "このチャンネルでは、イスに座ったままできる体操を、月・水・金の朝7時にお届けしています。"),
                                         (f"{VS}/self-03.wav", "一本10分。痛いところはお休みして、できた分だけで大丈夫です。"),
                                         (f"{VS}/self-04.wav", "体操仲間のことを、ふし友と呼んでいます。"),
                                         (f"{VS}/self-05.wav", "無理せんでええよ。よかったら、一緒にゆっくり体を動かしましょう。")])]),
}
HERO_Y = 330

def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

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

def sub_events(text, a, b, off):
    lines = wrap(text); tot = sum(len(l) for l in lines); out = []
    for k in range(0, len(lines), 2):
        part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
        out.append((a + (b - a) * n0 / tot + off, a + (b - a) * n1 / tot + off, "Sub", "\\N".join(part)))
    return out

def main(key):
    name, (x, y, w, h), title, title2, note, foot2, segs = PRESETS[key]
    ev, inputs, fl, off = [], [], [], 0.0; n = len(segs)
    for i, sg in enumerate(segs):
        if sg[0] == "ep":
            _, ep, t0, t1 = sg; L = t1 - t0
            for s in SUBS[ep]:
                if t0 <= s["start"] < t1 - 0.15: ev += sub_events(s["text"], s["start"] - t0, min(s["end"], t1) - t0, off)
            vsrc, asrc = SRC[ep]
            inputs += ["-ss", str(t0), "-t", f"{L + 0.5:.3f}", "-i", vsrc, "-ss", str(t0), "-t", f"{L + 0.5:.3f}", "-i", asrc]
            fl.append(f"[{2 * i + 1}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono[a{i}]")
        else:
            _, ep, it0, lines = sg; t = 0.4; parts = []
            for wv, tx in lines:
                d = dur(wv); ev += sub_events(tx, t, t + d, off); parts.append((wv, t)); t += d + GAP
            L = t + 0.2; vsrc, _ = SRC[ep]
            inputs += ["-ss", str(it0), "-t", f"{L + 0.5:.3f}", "-i", vsrc]
            amix = []
            for j, (wv, ts) in enumerate(parts):
                inputs += ["-i", wv]
            base = sum(2 if s[0] == "ep" else 1 + len(s[3]) for s in segs[:i])
            for j, (wv, ts) in enumerate(parts):
                ms = int(ts * 1000)
                fl.append(f"[{base + 1 + j}:a]aresample=48000,aformat=channel_layouts=mono,adelay={ms}[s{i}_{j}]"); amix.append(f"[s{i}_{j}]")
            fl.append(f"{''.join(amix)}amix=inputs={len(amix)}:normalize=0,apad,atrim=0:{L:.3f},asetpts=PTS-STARTPTS[a{i}]")
        base = sum(2 if s[0] == "ep" else 1 + len(s[3]) for s in segs[:i])
        fl.append(f"[{base}:v]trim=0:{L:.3f},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos,fps=30[v{i}]")
        sg_off = off; off += L - (XF if i < n - 1 else 0)
        if i == 0: vl, al = "[v0]", "[a0]"
        else:
            fl.append(f"{vl}[v{i}]xfade=transition=fade:duration={XF}:offset={sg_off:.3f}[vx{i}]")
            fl.append(f"{al}[a{i}]acrossfade=d={XF}[ax{i}]"); vl, al = f"[vx{i}]", f"[ax{i}]"
    DUR = round(off, 3)
    ev = [e for e in ev if e[0] < DUR]
    ev += [(0, DUR, "Title", title), (0, DUR, "Title2", title2), (0, DUR, "Foot", "セッちゃんのイス体操"), (0, DUR, "Foot2", foot2)]
    if note: ev.append((0, DUR, "Note", note))
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat')] + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ass = os.path.join(HERE, "build", f"{name}.ass")
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{name}.mp4"))
    fl.append(f"{vl}null[hero0]"); fl.append(endcard.hero("[hero0]", "[hero]", DUR))
    fl.append(f"color=c=0x4A3626:s=1080x1920:r=30:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]")
    fl.append(f"{al}afade=t=out:st={DUR - 0.4}:d=0.4[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                    "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    main(sys.argv[1])
