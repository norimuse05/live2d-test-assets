#!/usr/bin/env python3
"""12/28〜1/3週の Shorts 11本（work-orders/shorts-next-batch-20261228、決定 reviews/shorts-direction-20261216/decision-final.md）
-> production/shorts/daily/<name>-v4.mp4（1080x1920・30fps、締めは v4 型）

決定どおり:
- 冒頭: 最初の合図と見本の動きを1秒以内に（前置きの説明は外す。安全の注意は補足テロップ／左上の札で常時）
- 種目は大動作中心。小さい動きは単体で出さない（足首は横から見た2段構成＝make-shorts-legzoom.py）
- 締めは v4 固定（大きく上へ＋続きの中身1行＋締めの下で反復を続ける）。ENDCARD=3.5 ENDCARD_STYLE=v4 で走らせる
- 変えるのは画角だけ: 比較の組 A=体側伸ばし（12/28 通常 ↔ 1/1 寄り）、B=背伸び（12/30 通常 ↔ 1/3 寄り）。どちらも夜20:00枠・同じ区間・同じ尺
素材: 第3〜5本目は build-ep.py の字幕なし中間物（/tmp/build-cache/ep0N、EP0N_BUILD で変更可、鏡映し済み）。
      第1本目は reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4（帯 x=520〜1400 を反転して鏡映し）＋音は完成版 v3-2。
使い方: ENDCARD=3.5 ENDCARD_STYLE=v4 python3 make-shorts-20261228-week.py <key>|all
2026-12-16 dot検品の修正（work-orders/shorts-next-batch-20261228/fix-order.md）: FIX=1 で <name>-fix-v4.mp4 を書く（ENDCARD_POS=low と一緒に）
- 締めで反復を繰り返さない: 最後の区間の映像を本編の続き（戻し→待機）のまま ENDCARD 秒延ばす（音は元の終わりで切る）
- A組の方向: 前半は右手を上げて左へ、後半は左手を上げて右へ（上帯と左上の札を声に合わせる）
- 寄り CLOSE_UP を 880角に（体側の横に振る手・背伸びの横に開く手が切れない）。通常は 1040角のまま
- 1/2朝ひねりは右・左を2回ずつ（305.8〜345.7）、1/3朝は深呼吸をやめて第2本目のゆっくり肩回し（前2回→後ろ2回）
2026-12-16 dot再検品（fix-order2.md / round2-dot.md）:
- A組（体側）: 元の見本は上げた手の指先が y=36 で水平に切れている -> 切り出しを y=38 から（切れ目を画面の上端に合わせる）。
  方向は左上の札をやめ、上帯2行目を「右手を上げて 左へ 2回」→（23.5秒）「左手を上げて 右へ 2回」に切り替える（腕の通り道に札を置かない）
- 1/3朝肩回し: 第2本目の「いち」「に」は語頭が弱く話し声より約19dB小さい -> その4か所を消し、count-ichi/ni の頭を持ち上げ話し声の音量にそろえて置き直す。
  札は 0〜13.7秒「前に回す」→ 13.7秒「次は 後ろ」→ 16.1秒（後ろの「いち」）「後ろに回す」"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
B = {e: os.environ.get(f"{e.upper()}_BUILD", f"/tmp/build-cache/{e}") for e in ("ep03", "ep04", "ep05")}
EP01_V = os.path.join(REPO, "reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4")
EP01_A = os.path.join(REPO, "production/ep01-v3/ep01-assembled-v3-2.mp4")
HERO_Y, XF, FPS = 330, 0.3, 30
FULL = (440, 0, 1040, 1040)      # 通常（全身。上げた手が切れない）
FULL_A = (440, 38, 1040, 1040)   # A組 通常（元の見本の指先の切れ目 y=36 を画面の上端へ）
CLOSE_A = (510, 38, 880, 880)    # A組 寄り
STD = (480, 110, 960, 960)       # 通常（これまでの全身の画角）
CLOSE_UP = (510, 0, 880, 880)    # 寄り（2026-12-16 dot: 720角は体側の切替・背伸びの横開きで手先が切れた -> 880角）
FIX = os.environ.get("FIX") == "1"
EP02_B = os.path.join(REPO, "production/ep02/build")  # build-audio-ep02.py / build-video-ep02.py で作る（コミットしない）
# 膝（横向き）は伸ばした足先まで入るよう、体と足の範囲で切る（右足は画面右へ、左足は画面左へ伸びる）
# key: (出力名, 回, [(t0, t1), ...], crop, 題字, 2行目, 補足テロップ, 左上の札, 下の本編名, 締めの続きの中身, 締めの下で続ける反復の頭（出力の秒）)
PRESETS = {
    "1228": ("20261228-sidebend", "ep05", [(395.9, 444.0)], FULL_A, "座ったまま 体の横のばし", "左へ2回 → 右へ2回",
             "反対側のお尻は浮かさない", None, "本編は 腰まわりをゆっくり10分", "本編は ひねりと背伸びも一緒に", 0.2),
    "1229am": ("20261229-morning-breath", "ep03", [(69.6, 99.84)], STD, "朝の 深呼吸", "腕を広げて 3回",
               "肩が痛い方は、上がるところまで", None, "本編は 膝をいたわる10分", "本編は 膝と足首も一緒に", 0.2),
    "1229": ("20261229-knee-right", "ep03", [(208.9, 239.3)], (600, 90, 900, 900), "座ったまま 膝伸ばし", "右足 5回",
             "膝の裏が痛い方は、伸ばし切らなくて大丈夫", None, "本編は 膝をいたわる10分", "本編は 左足と足首も一緒に", 0.3),
    "1230": ("20261230-backstretch", "ep05", [(457.2, 484.4)], FULL, "座ったまま 背伸び", "伸ばして・止めて・下ろす 3回",
             "肩が痛い方は、上がるところまで", None, "本編は 腰まわりをゆっくり10分", "本編は 体の横のばしも一緒に", 0.2),
    "1231am": ("20261231-morning-knee-left", "ep03", [(262.9, 293.3)], (240, 90, 900, 900), "朝の 膝伸ばし", "左足 5回",
               "膝の裏が痛い方は、伸ばし切らなくて大丈夫", None, "本編は 膝をいたわる10分", "本編は 右足とかかとも一緒に", 0.3),
    "1231": ("20261231-elbow", "ep01", [(343.9, 367.9)], (500, 20, 920, 920), "座ったまま 肘の曲げ伸ばし", "曲げて・伸ばす 4回",
             "肩が痛い方は、小さく動かして大丈夫", None, "本編は 座ったまま全身10分", "本編は 首・肩・足まで一緒に", 0.1),
    "0101": ("20270101-sidebend-close", "ep05", [(395.9, 444.0)], CLOSE_A, "座ったまま 体の横のばし", "左へ2回 → 右へ2回",
             "反対側のお尻は浮かさない", None, "本編は 腰まわりをゆっくり10分", "本編は ひねりと背伸びも一緒に", 0.2),
    "0102am": ("20270102-morning-twist", "ep05", [(305.6, 345.8)], STD, "朝の 体のひねり", "右・左 2回ずつ",
               "お尻はイスにつけたまま", "息は止めずに\\N膝は内側に倒さない", "本編は 腰まわりをゆっくり10分", "本編は 骨盤と体の横も一緒に", 0.2),
    "0103": ("20270103-backstretch-close", "ep05", [(457.2, 484.4)], CLOSE_UP, "座ったまま 背伸び", "伸ばして・止めて・下ろす 3回",
             "肩が痛い方は、上がるところまで", None, "本編は 腰まわりをゆっくり10分", "本編は 体の横のばしも一緒に", 0.2),
    "0103am": ("20270103-morning-shoulder-slow", "ep02", [(489.2, 521.3)], (500, 20, 920, 920), "朝の ゆっくり肩回し", "前に2回 → 後ろに2回",
               "痛い方は、小さく回して大丈夫", None, "本編は 肩と首をゆっくり動かす10分", "本編は 首を向ける・倒すも一緒に", 0.2),
}
# 左上の札（区間の頭からの秒）: A組は声「今度は、左手を上に上げて、右へ傾けます」（出力23.5秒）で切り替える
SIDES = {}
TITLE2_SWITCH = {k: [(0, 23.5, "右手を上げて 左へ 2回"), (23.5, 99, "左手を上げて 右へ 2回")] for k in ("1228", "0101")}
SIDES["0103am"] = [(0, 13.7, "前に回す"), (13.7, 16.1, "次は 後ろ"), (16.1, 99, "後ろに回す")]  # 「前に、二回」の声の前（静止気味）は外して「いち」から
# 1/3朝: 置き直す数の声（本編の秒, ファイル）
RECOUNT = {"0103am": [(489.3, "talk-ichi"), (497.3, "count-ni"), (505.3, "talk-ichi", 6), (513.3, "count-ni")]}  # 3つ目の数字: 仕上げの loudnorm（動的）でここだけ約6dB下がるので先に上げておく
# 2026-12-16 dot round3: 語頭を持ち上げても count-ichi は「ち」に聞こえる（この声の「い」は「ち」より12dB弱い）
# -> 「いち」は第5本目の小話「一枚一枚、…」（ep05/voice/s-talk2-05.wav）の文頭 0.27〜0.53秒（「い」と「ち」がほぼ同じ強さ、次の「ま」の前で切る）
RECOUNT_SRC = {"talk-ichi": ("production/ep05/voice/s-talk2-05.wav", 0.27, 0.53, 0), "count-ni": ("production/ep02/voice/count-ni.wav", 0, None, 11),
               "count-ichi": ("production/ep02/voice/count-ichi.wav", 0, None, 11)}

def recount_wav(name):
    """count-ichi/ni の語頭（い／に の立ち上がり 0.13秒）を +11dB 持ち上げ、全体を話し声（有声部 RMS −9dBFS）にそろえる"""
    import numpy as np, wave
    rel, ta, tb, boost = RECOUNT_SRC[name]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-i", os.path.join(REPO, rel), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(float) / 32768
    x = x[int(ta * 48000): None if tb is None else int(tb * 48000)].copy(); fd = 480
    x[:fd] *= np.linspace(0, 1, fd); x[-fd:] *= np.linspace(1, 0, fd)
    g = np.ones(len(x)); n0, n1 = int(0.09 * 48000), int(0.14 * 48000)
    g[:n0] = 10 ** (boost / 20); g[n0:n1] = np.linspace(10 ** (boost / 20), 1, n1 - n0); x = x * g
    w = 480; r = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)]); act = r[r > r.max() * 0.3]
    x *= 10 ** (-9 / 20) / np.sqrt(np.mean(act ** 2)); x *= min(1.0, 0.85 / np.abs(x).max())
    out = os.path.join(HERE, "build", f"recount-{name}.wav")
    with wave.open(out, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes((x * 32767).astype(np.int16).tobytes())
    return out
EXTRA_DIGITS = {"1229am": [(str(i + 1), 69.84 + 10 * i, 79.74 + 10 * i) for i in range(3)],  # 深呼吸も大きい連番（dot 2026-12-16）
                "1231": [(str(i + 1), 344.03 + 6 * i, 349.85 + 6 * i) for i in range(4)]}  # 第1本目の肘は plan に数字が無い
# 2026-12-17 差し替え（work-orders/shorts-swap-20261217）: 12/19 腕を横に上げる・12/20 深呼吸。前置きの説明を外し最初の「上げてー」「吸ってー」から。
# FIX=1 ENDCARD=3.5 ENDCARD_STYLE=v4 ENDCARD_POS=low で <name>-v4.mp4（-fix は付けない）。
# 12/19 は次の「上げてー」が下ろした2秒後に来るので、締めは続きを見せず最後のコマ（腕を下ろした待機）で止めて延ばす（FREEZE）
PRESETS["1219"] = ("20261219-arms-side-swap-fix", "ep02", [(261.1, 307.5)], FULL, "座ったまま 腕を横に上げる", "上げて・下ろす 8回",
                   "痛い方は、上がるところまで", None, "本編は 肩と首をゆっくり動かす10分", "本編は 首を向ける・倒すも一緒に", 0.2)
PRESETS["1220"] = ("20261220-breath-swap", "ep01", [(105.5, 130.8)], FULL, "寝る前に 深呼吸", "腕を広げて 3回",
                   "肩が痛い方は、上がるところまで", None, "本編は 座ったまま全身10分", "本編は 首・肩・足まで一緒に", 0.2)
EXTRA_DIGITS["1219"] = [(str(i + 1), 261.27 + 6 * i, 266.9 + 6 * i) for i in range(8)]
EXTRA_DIGITS["1220"] = [(str(i + 1), 105.73 + 8 * i, 113.6 + 8 * i) for i in range(3)]
NOFIX = ("0103am", "1219", "1220"); FREEZE = ("1219",)
# dot 2026-12-17（shorts-swap-20261217/fix-order.md）: 8回目の「下ろしてー」の途中で止めていた -> 映像だけ手が膝に戻るところ（区間の終わり+1.55秒）まで進めてから止める
FREEZE_AT = {"1219": 1.55}
# 1/2 20:00 は足首（横から見た2段構成）: make-shorts-legzoom-ep04.py（別スクリプト）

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
    if lines and 0 < len(text) <= 2:
        t = lines.pop() + text; ks = [i + 1 for i, ch in enumerate(t[:-3]) if ch in "はがをにもでと"]
        k = min(ks, key=lambda i: abs(i - len(t) / 2)) if ks else len(t) // 2
        lines.append(t[:k]); text = t[k:]
    return lines + ([text] if text else [])

def plan(ep):
    if ep == "ep02":
        p = json.load(open(os.path.join(EP02_B, "plan-ep02.json")))
        return p["subtitles"], p["digits"]
    if ep == "ep01":
        p = json.load(open(os.path.join(REPO, "production/ep01-v3/build/plan-v3.json")))
        subs = [{"text": u[0], "start": u[1], "end": u[2]} for s in p["subtitles"] for u in s["units"]]
        return subs, [d for d in p["digits"]]
    p = json.load(open(os.path.join(REPO, f"production/{ep}/build/plan.json")))
    return p["subtitles"], p["digits"]

def main(key):
    name, ep, segs, (x, y, w, h), title, title2, note, side, foot2, promise, loop0 = PRESETS[key]
    if FIX and key not in NOFIX: name += "-fix"
    subs, digits = plan(ep)
    digits = digits + [{"text": a, "start": b, "end": c} for a, b, c in EXTRA_DIGITS.get(key, [])]
    ev, ins, fl, off, n = [], [], [], 0.0, len(segs)
    for i, (t0, t1) in enumerate(segs):
        L = round(t1 - t0, 3)
        LV = L + (endcard.EXT + 0.4 if FIX and i == n - 1 and key not in FREEZE else FREEZE_AT.get(key, 0) if i == n - 1 else 0)  # 締めは本編の続き（戻し→待機）をそのまま見せる
        for s in subs:
            if t0 - 0.05 <= s["start"] < t1 - 0.15:
                lines = wrap(s["text"]); tot = sum(len(l) for l in lines)
                for k in range(0, len(lines), 2):
                    part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part)
                    a = s["start"] + (s["end"] - s["start"]) * n0 / tot; b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                    ev.append((max(0, a - t0) + off, min(b, t1) - t0 + off, "Sub", "\\N".join(part)))
        for d in digits:
            if t0 - 0.05 <= d["start"] < t1 - 0.3: ev.append((max(0, d["start"] - t0) + off, min(d["end"], t1) - t0 + off, "Digit", d["text"]))
        if ep == "ep01":
            ins += ["-ss", str(t0), "-t", f"{LV + 0.5:.3f}", "-i", EP01_V, "-ss", str(t0), "-t", f"{L + 0.5:.3f}", "-i", EP01_A]
            fl.append(f"[{2 * i}:v]trim=0:{LV:.3f},setpts=PTS-STARTPTS,split[p{i}][q{i}];[q{i}]crop=880:1080:520:0,hflip[f{i}];[p{i}][f{i}]overlay=520:0,"
                      f"crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos,fps={FPS}[v{i}]")
        else:
            bd = EP02_B if ep == "ep02" else B[ep]
            ins += ["-ss", str(t0), "-t", f"{LV + 0.5:.3f}", "-i", os.path.join(bd, f"{ep}-main-silent.mp4"),
                    "-ss", str(t0), "-t", f"{L + 0.5:.3f}", "-i", os.path.join(bd, f"{ep}-audio-norm.wav")]
            fl.append(f"[{2 * i}:v]trim=0:{LV:.3f},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1080:flags=lanczos,fps={FPS}[v{i}]")
        fl.append(f"[{2 * i + 1}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono[a{i}]")
        sg = off; off += L - (XF if i < n - 1 else 0)
        if i == 0: vl, al = "[v0]", "[a0]"
        else:
            fl.append(f"{vl}[v{i}]xfade=transition=fade:duration={XF}:offset={sg:.3f}[vx{i}]")
            fl.append(f"{al}[a{i}]acrossfade=d={XF}[ax{i}]"); vl, al = f"[vx{i}]", f"[ax{i}]"
    DUR = round(off, 3)
    ev += [(0, DUR, "Title", title)] + ([(a, min(b, DUR), "Title2", tx) for a, b, tx in TITLE2_SWITCH[key]] if key in TITLE2_SWITCH else [(0, DUR, "Title2", title2)]) + [ (0, DUR, "Foot", "セッちゃんのイス体操"), (0, DUR, "Foot2", foot2), (0, DUR, "Note", note)]
    if side: ev.append((0, min(10.0, DUR), "Side2", side))
    for a, b, tx in SIDES.get(key, []): ev.append((a, min(b, DUR), "Side2", tx))
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat')]
    hdr += ("Style: Side2,Noto Sans CJK JP,56,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,"
            f"{HERO_Y + 20},1\n")
    hdr += "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ass = os.path.join(HERE, "build", f"{name}.ass")
    ev = endcard.events(ev, DUR, promise=promise); hdr = endcard.styles(hdr)
    ev = [(a, endcard.total(DUR) if (st == "Title2" and abs(b - DUR) < 1e-6) else b, st, tx) for a, b, st, tx in ev]  # 切り替える上帯も締めまで残す
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{name}.mp4"))
    fl.append(f"{vl}null[hero0]"); fl.append((f"[hero0]tpad=stop_mode=clone:stop_duration={endcard.EXT + 0.4}[hero]" if key in FREEZE else "[hero0]null[hero]") if FIX else endcard.hero("[hero0]", "[hero]", DUR, loop_from=loop0))
    fl.append(f"color=c=0x4A3626:s=1080x1920:r={FPS}:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]")
    if key in RECOUNT:
        t0 = segs[0][0]; k0 = ins.count("-i")
        for j, (tc, nm, *gd) in enumerate(RECOUNT[key]):
            c = tc - t0
            fl.append(f"{al}volume=0:enable='between(t,{max(0, c - 0.05):.3f},{c + 1.0:.3f})'[rm{j}]"); al = f"[rm{j}]"
            ins += ["-i", recount_wav(nm)]; ms = int(round(c * 1000))
            fl.append(f"[{k0 + j}:a]aresample=48000,aformat=channel_layouts=mono,volume={gd[0] if gd else 0}dB,adelay={ms}[rc{j}]")
        fl.append(f"{al}" + "".join(f"[rc{j}]" for j in range(len(RECOUNT[key]))) + f"amix=inputs={len(RECOUNT[key]) + 1}:normalize=0:duration=first[rcx]"); al = "[rcx]"
    fl.append(f"{al}afade=t=in:d=0.05,afade=t=out:st={DUR - 0.4:.3f}:d=0.4[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                    "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    for k in (PRESETS if sys.argv[1] == "all" else [sys.argv[1]]): main(k)
