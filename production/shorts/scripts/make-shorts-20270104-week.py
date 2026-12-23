#!/usr/bin/env python3
"""1/4〜1/10週の Shorts 11本（reviews/lineup-20270104/decision-final.md、2026-12-23 せいたろう「この2者一致で編成を確定して制作発注へ」）
-> production/shorts/daily/<name>.mp4（1080x1920・30fps、ループ形）

決定どおり:
- ループ形を全本標準（reviews/shorts-growth-result-20261219/decision-final.md）:
  締めの静止はなし。締め文字（v4・下側 low の3段）は最後の1回の「下ろし／戻し」に重ねる。最後のコマは冒頭のコマにそろえ、
  最後の0.3秒で冒頭のコマへ溶かして頭へつながる形にする。合図のない余分な反復は入れない。
  締めの声（voice-endcard/endcard-01.wav「続きは、10分の本編で、ご一緒しましょう。」）は最後の合図の声が終わった直後、
  待機姿勢へ戻るところに置き、ループの継ぎ目より前に言い終える。
- 冒頭A/B（2026-12-18決定A）: かかと・腕上げの2組。変えるのは0〜1秒の見本の出し方だけ。
  A=いつもの見本（待機姿勢から、最初の合図は0.13秒）。
  B=動き出しの向きが読める姿勢から開始（最初の上げ始めから delta 秒＝かかと0.6・腕1.0秒進んだコマが0秒目、腕は0〜1.5秒に大矢印）。
    最初の合図の声は欠けないよう、元の合図をまるごと0秒に置き直す（その下の元の音は消す）。頂点からは始めない。
- 伸びた2本（12/18かかと・12/19腕）と同じ絵にしない: かかとは第3本目の後半4回（12/24で使った前半3回の続き）、
  腕は第6本目の区間（声の間合いが違う）。背伸び・横のばしは12/28週（第5本目）と別の本編の区間。
- 挨拶は冒頭に足さない（opening-mono-20261223 決定）。題名は平叙（問い形の比較は翌週）。回数は伏せない。
素材（どれも字幕なし中間物・鏡映し済み）: 第3本目 /tmp/build-cache/ep03c、第4本目 ep04c、第5本目 ep05c（EP0N_BUILD で変更可）、
  第6本目 production/ep06/build（build-ep.py ep06 の中間物）。作り方は build-ep.py の plan→build_audio→build_video。
寄り2段（かかと・膝）: 上段=本編の脚の寄り、下段=筋肉パネル（production/ep01-v3/materials）を本編の周期に合わせて毎回頭出し＋大矢印。
使い方: python3 make-shorts-20270104-week.py <key>|all   （ENDCARD 等の環境変数は不要。中で v4・low を使う）"""
import json, os, subprocess, sys, wave
import numpy as np
os.environ.update({"ENDCARD": "3.5", "ENDCARD_STYLE": "v4", "ENDCARD_POS": "low"})
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
import importlib.util
_s = importlib.util.spec_from_file_location("lz", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-legzoom.py"))
lz = importlib.util.module_from_spec(_s); _s.loader.exec_module(lz)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build", "w0104"); os.makedirs(BUILD, exist_ok=True)
SRC = {"ep03": os.environ.get("EP03_BUILD", "/tmp/build-cache/ep03c"), "ep04": os.environ.get("EP04_BUILD", "/tmp/build-cache/ep04c"),
       "ep05": os.environ.get("EP05_BUILD", "/tmp/build-cache/ep05c"), "ep06": os.environ.get("EP06_BUILD", os.path.join(REPO, "production/ep06/build"))}
MAT = os.path.join(REPO, "production/ep01-v3/materials")
VOICE = os.path.join(HERE, "voice-endcard", "endcard-01.wav"); V0, V1 = 0.27, 3.05   # 声の有る範囲（ファイル内の秒）
HERO_Y, FPS, LOOPX, DELTA = 330, 30, 0.3, 0.4
FULL = (440, 0, 1040, 1040); FULL_A = (440, 38, 1040, 1040); UPPER = (500, 20, 920, 920); STD = (480, 110, 960, 960)
FOOT2 = {"ep03": "本編は 膝をいたわる10分", "ep04": "本編は 朝起きてすぐ10分", "ep05": "本編は 腰まわりをゆっくり10分", "ep06": "本編は 背中と姿勢の10分"}
# 寄り2段: (筋肉パネル, パネルの長さ, 頂点, 下げ始め, パネルの切り出し y, 上段の切り出し (x, y, w, h), 下段の矢印の中心x, 横の札)
ZOOM = {"heel": ("muscle-heel-raise-v3.6.mp4", 6.0, 2.0, 3.0, 320, (660, 680, 600, 300), 830, "横から見ると　かかとを上げる"),
        "knee": ("muscle-knee-extension-v3.6.mp4", 6.0, 2.0, 3.0, 150, (600, 520, 920, 460), 250, "筋肉で見ると　太ももの前")}
# 矢印の出る区間（回の頭からの秒）。膝は伸ばした足を2〜4秒止めるので、止めの間は矢印なし（dot 2026-12-23: 戻りの矢印が早い）
ARROW_PH = {"heel": ((0, 3.0), (3.0, 6.0)), "knee": ((0, 2.0), (4.0, 6.0))}
MIN_CLOSE = 2.0   # 締め文字を全部読める時間（dot 2026-12-23: 膝は0.85秒しか出ていなかった）
P = {}
def preset(key, **kw): P[key] = kw
# 実験（冒頭A/B）。onsets は各回の頭（本編の秒）。end は最後に待機姿勢へ戻り切る秒
for v in "AB":
    preset(f"heel{v}", name=f"2027010{4 if v == 'A' else 6}-heel-{v}-fix", ep="ep03", zoom="heel", onsets=[411.9, 417.9, 423.9, 429.9], period=6,
           end=435.9, variant=v, ghost_at=2.0, title="座ったまま かかと上げ", title2="かかと 4回", note="イスの座面を持っても大丈夫",
           promise="本編は 膝と足首も一緒に")
    preset(f"arms{v}", name=f"2027010{7 if v == 'A' else 5}-arms-side-{v}-fix2", ep="ep06", crop=FULL,
           onsets=[298.46 + 6 * i for i in range(6)], period=6, end=334.46, variant=v, ghost_at=3.0, title="座ったまま 腕を横に上げる",
           title2="上げて・下ろす 6回", note="痛みが出たら、お休みしましょう", promise="本編は 背中の伸びと姿勢も一緒に",
           arrows=[(150, 520), (930, 520)])
# 固定7本
preset("back0105", name="20270105-morning-backstretch", ep="ep04", crop=FULL, onsets=[303.92, 312.92, 321.92], period=9, end=330.92,
       title="朝の 背伸び", title2="伸ばして・止めて・下ろす 3回", note="肩が痛い方は、上がるところまで", promise="本編は 足踏みと肩も一緒に")
preset("march0107", name="20270107-morning-march-fix", ep="ep04", crop=STD, onsets=[401.54 + 4 * i for i in range(5)], period=4, end=421.54,
       title="朝の 座ったまま足踏み", title2="右、左 で 20歩", note="イスの座面を持っても大丈夫", promise="本編は 背伸びと肩も一緒に",
       close_at=421.54)
preset("side0108", name="20270108-sidebend-fix", ep="ep06", crop=FULL_A, onsets=[354.18, 364.18, 381.82, 391.82], period=10, end=404.7,
       title="座ったまま 体の横のばし", title2_switch=[(0, 377.5, "右手を上げて 左へ 2回"), (377.5, 402.1, "左手を上げて 右へ 2回"), (402.1, 999, "左右 2回ずつ")],
       note="反対側のお尻は浮かさない", promise="本編は 背伸びと姿勢も一緒に", close_at=397.8,
       prefix={"v0": 341.42, "v1": 344.52, "L": 4.4, "voice": ("production/ep05/voice/s07-sidebend-01.wav", 2.85, 6.95),
               "sub": "右手を上に上げて、左手は、イスの横に下ろします。"})
preset("knee0109", name="20270109-morning-knee-zoom-fix2", ep="ep03", zoom="knee", onsets=[209.16, 215.16, 221.16, 227.16], period=6, end=233.16,
       title="朝の 膝伸ばし", title2="右足 4回", note="痛みが出たら、お休みしましょう", promise="本編は 足首とかかとも一緒に", hold=True, close_at=233.16)
preset("back0109", name="20270109-backstretch", ep="ep06", crop=FULL, onsets=[423.0, 432.0, 441.0, 450.0], period=9, end=459.0,
       title="座ったまま 背伸び", title2="伸ばして・止めて・下ろす 4回", note="腰を反らしすぎない", promise="本編は 体の横のばしも一緒に")
preset("shrug0110", name="20270110-morning-shrug-fix", ep="ep05", crop=UPPER, onsets=[104.26 + 6 * i for i in range(6)], period=6, end=140.26,
       title="朝の 肩すくめ", title2="上げて・ストン 6回", note="痛みが出たら、お休みしましょう", promise="本編は 骨盤とひねりも一緒に")
preset("march0110", name="20270110-march-legs-fix", ep="ep04", crop=(640, 400, 640, 640), onsets=[367.28 + 4 * i for i in range(6)], period=4,
       end=391.28, title="座ったまま 足踏み", title2="右、左 で 24歩", note="イスの座面を持っても大丈夫", promise="本編は 背伸びと肩も一緒に",
       close_at=391.28, hold=True)

def run(a): subprocess.run(["ffmpeg", "-y", "-v", "error"] + a, check=True)
def ass_time(s):
    s = max(0.0, s); return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"

def load_audio(path, t0, t1):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "0", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", path, "-ac", "1", "-ar", "48000",
                                      "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
    return x

def speech_bounds(x, sr=48000, thr_db=-38):
    w = 480; r = np.array([np.sqrt(np.mean(x[i:i + w] ** 2) + 1e-12) for i in range(0, max(1, len(x) - w), w)])
    on = np.where(20 * np.log10(r) > thr_db)[0]
    return (None, None) if len(on) == 0 else (on[0] * w / sr, (on[-1] + 1) * w / sr)

def zoom_panel(z, t0, L, onsets, period, out):
    """下段 1080x540: 筋肉パネルを本編の各回の頭に合わせて頭出し（回の外は最初のコマで止める）"""
    f, cdur, _, _, py = ZOOM[z][:5]; src = os.path.join(MAT, f); parts = []; cur = t0
    for o in onsets:
        a, b = max(o, t0), min(o + period, t0 + L)
        if b <= a: continue
        if a > cur + 1e-3: parts.append(("still", a - cur))
        parts.append(("cyc", a - o, b - a)); cur = b
    if t0 + L > cur + 1e-3: parts.append(("still", t0 + L - cur))
    ins, fl = [], []
    for i, p in enumerate(parts):
        ins += ["-i", src]
        if p[0] == "still":
            fl.append(f"[{i}:v]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={p[1]:.3f},trim=0:{p[1]:.3f},setpts=PTS-STARTPTS[p{i}]")
        else:
            fl.append(f"[{i}:v]fps={FPS},trim={p[1]:.3f}:{p[1] + p[2]:.3f},setpts=PTS-STARTPTS[p{i}]")
    fl.append("".join(f"[p{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0,crop=800:400:0:{py},scale=1080:540:flags=lanczos,format=yuv420p[o]")
    run(ins + ["-filter_complex", ";".join(fl), "-map", "[o]", "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "14", "-r", str(FPS), out])

def main(key):
    c = P[key]; ep, onsets, per = c["ep"], c["onsets"], c["period"]; v = c.get("variant", "A")
    vid, aud = os.path.join(SRC[ep], f"{ep}-main-silent.mp4"), os.path.join(SRC[ep], f"{ep}-audio-norm.wav")
    pl = json.load(open(os.path.join(REPO, f"production/{ep}/build/plan.json")))
    s0 = onsets[0] - 0.13   # A/B共通（dot 2026-12-23: Bも同じ時間軸。違いは0〜1秒の重ね表示だけ）
    pre = c.get("prefix"); PRE = pre["L"] if pre else 0.0   # 冒頭の待機→腕を上げる部分（横のばし）
    def T(t): return PRE + t - s0   # 本編の秒 -> 出力の秒
    last_cues = [s for s in pl["subtitles"] if onsets[-1] - 0.05 <= s["start"] < c["end"]]
    xa = load_audio(aud, s0, c["end"] + 0.5)
    lc0 = last_cues[-1]["start"] - s0; _, se = speech_bounds(xa[int(lc0 * 48000): int((c["end"] - s0) * 48000)])
    a_end = lc0 + (se if se is not None else 1.0) + 0.08
    vstart = round(PRE + a_end + 0.12, 3); vlen = V1 - V0; fade = c.get("loop_fade", LOOPX)
    DUR = round(max(T(c["end"]) + 0.4, vstart + vlen + 0.25) + fade, 3)
    close_at = c.get("close_at") or max([s["start"] for s in last_cues if s["start"] > onsets[-1] + 0.3] or [onsets[-1]])
    DUR = round(max(DUR, T(close_at) + MIN_CLOSE + 0.3 + fade), 3)
    assert DUR <= 59.5, DUR
    xa = xa[:int(a_end * 48000)].copy(); xa[-480:] *= np.linspace(1, 0, 480)
    xv = load_audio(VOICE, V0, V1); xv[:240] *= np.linspace(0, 1, 240); xv[-960:] *= np.linspace(1, 0, 960)
    y = np.zeros(int(DUR * 48000), np.float32); k0 = int(PRE * 48000); y[k0:k0 + len(xa)] = xa[:len(y) - k0]
    if pre:
        f, a, b = pre["voice"]; xp = load_audio(os.path.join(REPO, f), a, b); xp[:240] *= np.linspace(0, 1, 240); xp[-480:] *= np.linspace(1, 0, 480)
        def act(x): r = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); return np.sqrt(np.mean(x[r > r.max() * 0.3] ** 2))
        xp *= act(xa) / act(xp)  # 声の元ファイルは未正規化なので、本編の声の大きさにそろえる
        kp = int(0.1 * 48000); y[kp:kp + len(xp)] += xp
    k = int(vstart * 48000); y[k:k + len(xv)] += xv[:max(0, len(y) - k)]
    rawwav = os.path.join(BUILD, f"{c['name']}-raw.wav")
    with wave.open(rawwav, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    # 文字。締めの3段は最後のループ溶かしが始まる前に消し終える（冒頭のコマに文字を混ぜない）
    close_at = c.get("close_at") or max([s["start"] for s in last_cues if s["start"] > onsets[-1] + 0.3] or [onsets[-1]])
    cs_ = round(T(close_at), 3); eend = round(DUR - fade, 3)
    ev = []
    if pre: ev.append((0.1, PRE, "Sub", "\\N".join(lz.wrap(pre["sub"]))))
    for s in pl["subtitles"]:
        if s0 - 0.3 <= s["start"] < c["end"] - 0.1:
            lines = lz.wrap(s["text"]); tot = sum(len(l) for l in lines)
            for j in range(0, len(lines), 2):
                part = lines[j:j + 2]; n0 = sum(len(l) for l in lines[:j]); n1 = n0 + sum(len(l) for l in part)
                a = s["start"] + (s["end"] - s["start"]) * n0 / tot; b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                ev.append((max(PRE, T(a)), min(T(b), PRE + a_end), "Sub", "\\N".join(part)))
    ds = [d for d in pl["digits"] if onsets[0] - 0.05 <= d["start"] < c["end"] - 0.3]
    renum = bool(ds) and ds[0]["text"] != "1"  # 本編の途中の回から切るときは 1 から数え直す（例: かかと後半は本編では 5〜8）
    for i, d in enumerate(ds):
        ev.append((T(max(d["start"], s0)), min(T(d["end"]), cs_), "Digit", str(i + 1) if renum else d["text"]))
    ev += [(0, DUR, "Title", c["title"]), (0, DUR, "Foot", "セッちゃんのイス体操"), (0, DUR, "Foot2", FOOT2[ep]), (0, cs_, "Note", c["note"]),
           (eend, DUR, "Note", "{\\fad(200,0)}" + c["note"])]  # 最後のコマを冒頭のコマ（補足あり）にそろえる
    if "title2_switch" in c: ev += [(0 if a <= 0 else T(a), min(DUR, T(b)), "Title2", tx) for a, b, tx in c["title2_switch"]]  # 本編の秒で指定
    else: ev.append((0, DUR, "Title2", c["title2"]))
    ev += [(cs_, eend, "End1", "{\\fad(250,300)}続きは10分の本編で"), (cs_, eend, "End2", "{\\fad(250,300)}" + c["promise"]),
           (cs_, eend, "End3", "{\\fad(250,300)}" + endcard.OP)]
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat')]
    z = c.get("zoom")
    if z:  # カウントは上段の右上、横の札は下段の左上
        hdr = hdr.replace("Style: Digit,Noto Sans CJK JP,280,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,3,0,40,524,1",
                          f"Style: Digit,Noto Sans CJK JP,260,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,9,0,40,{HERO_Y + 10},1")
        hdr += f"Style: Side,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,{HERO_Y + 540 + 20},1\n"
        ev += [(0, cs_, "Side", ZOOM[z][7]), (eend, DUR, "Side", "{\\fad(200,0)}" + ZOOM[z][7])]
    hdr = endcard.styles(hdr + "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ass = os.path.join(BUILD, f"{c['name']}.ass")
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev if b > a + 0.02) + "\n")
    # 映像（主役 1080x1080）。hold=True は区間の終わりのコマで止める（本編では次の回が続くので、合図のない動きを出さない）
    LM = DUR - PRE; Lsrc = (c["end"] - s0) if c.get("hold") else LM
    ins = ["-ss", f"{s0:.3f}", "-t", f"{Lsrc + 1:.3f}", "-i", vid]; fl = []
    hold = f",tpad=stop_mode=clone:stop_duration={LM - Lsrc + 0.5:.3f}" if c.get("hold") else ""
    if z:
        f, cdur, pk, lo, py, (x, y_, w, h), ax, _ = ZOOM[z]
        pt = os.path.join(BUILD, f"{c['name']}-panel.mp4"); zoom_panel(z, s0, LM, onsets, per, pt)
        up, dn = os.path.join(BUILD, "arrow-up.png"), os.path.join(BUILD, "arrow-down.png")
        lz.arrow(up, True, (0xE5, 0x39, 0x35, 255)); lz.arrow(dn, False, (0x1E, 0x6F, 0xD9, 255))
        ins += ["-i", pt, "-loop", "1", "-i", up, "-loop", "1", "-i", dn]
        fl.append(f"[0:v]trim=0:{Lsrc:.3f},setpts=PTS-STARTPTS{hold},trim=0:{LM:.3f},crop={w}:{h}:{x}:{y_},scale=1080:540:flags=lanczos,fps={FPS}[top]")
        fl.append(f"[1:v]setpts=PTS-STARTPTS,fps={FPS}[bot]"); fl.append("[top][bot]vstack[s0]"); lay = "[s0]"; n = 0
        for o in onsets:
            for (a, b, im) in ((o + ARROW_PH[z][0][0], o + ARROW_PH[z][0][1], 2), (o + ARROW_PH[z][1][0], o + ARROW_PH[z][1][1], 3)):
                a, b = max(a - s0, 0), min(b - s0, cs_ - PRE)
                if b - a < 0.1: continue
                n += 1; fl.append(f"{lay}[{im}:v]overlay={ax - 100}:{540 + 120}:enable='between(t,{a:.3f},{b - 0.04:.3f})'[s{n}]"); lay = f"[s{n}]"
        fl.append(f"{lay}fps={FPS},format=yuv420p[m0]")
    else:
        x, y_, w, h = c["crop"]
        fl.append(f"[0:v]trim=0:{Lsrc:.3f},setpts=PTS-STARTPTS{hold},trim=0:{LM:.3f},crop={w}:{h}:{x}:{y_},scale=1080:1080:flags=lanczos,fps={FPS},format=yuv420p[m0]")
    if pre:
        x, y_, w, h = c["crop"]; ip = ins.count("-i")
        ins += ["-ss", f"{pre['v0']:.3f}", "-t", f"{pre['v1'] - pre['v0'] + 0.5:.3f}", "-i", vid]
        fl.append(f"[{ip}:v]trim=0:{pre['v1'] - pre['v0']:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={PRE:.3f},trim=0:{PRE:.3f},"
                  f"crop={w}:{h}:{x}:{y_},scale=1080:1080:flags=lanczos,fps={FPS},format=yuv420p[pv];[pv][m0]concat=n=2:v=1:a=0[h0]")
    else: fl.append("[m0]null[h0]")
    # ループ: 最後の fade 秒で、重ね表示の無い冒頭のコマへ溶かす
    fl.append(f"[h0]split[h1][h2];[h2]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,trim=0:{fade + 0.5:.3f},setpts=PTS-STARTPTS[f0];"
              f"[h1][f0]xfade=transition=fade:duration={fade:.3f}:offset={DUR - fade:.3f},trim=0:{DUR:.3f},setpts=PTS-STARTPTS[hl]")
    if v == "B":  # B: 0〜1秒だけ、向きの手がかり（行き先の姿勢を薄く重ね、大矢印）。1秒で消し、以後はAと同じ画面
        tp = T(onsets[0] + c["ghost_at"])
        fl.append(f"[hl]split[hm][hg];[hg]trim={tp:.3f}:{tp + 0.04:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1.2,format=rgba,"
                  f"colorchannelmixer=aa=0.38,fade=t=out:st=0.75:d=0.25:alpha=1[gh];[hm][gh]overlay=0:0:enable='between(t,0.03,1.0)'[hb]")
        lay = "[hb]"
        if c.get("arrows"):
            up = os.path.join(BUILD, "arrow-up.png"); lz.arrow(up, True, (0xE5, 0x39, 0x35, 255)); ia_ = ins.count("-i"); ins += ["-loop", "1", "-i", up]
            for j, (ax, ay) in enumerate(c["arrows"]):
                fl.append(f"{lay}[{ia_}:v]overlay={ax - 100}:{ay - 150}:enable='between(t,0.03,0.96)'[ar{j}]"); lay = f"[ar{j}]"
        fl.append(f"{lay}null[hero]")
    else: fl.append("[hl]null[hero]")
    ia = ins.count("-i"); ins += ["-i", rawwav]
    fl.append(f"color=c=0x4A3626:s=1080x1920:r={FPS}:d={DUR}[bg];[bg][hero]overlay=0:{HERO_Y}:shortest=1,subtitles='{ass}',format=yuv420p[v]")
    fl.append(f"[{ia}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,atrim=0:{DUR:.3f}[a]")
    out = os.path.join(HERE, "daily", f"{c['name']}.mp4")
    run(ins + ["-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]", "-t", f"{DUR:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
               "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    print("wrote", out, DUR, "s", f"voice@{vstart:.2f}", f"close@{cs_:.2f}")

if __name__ == "__main__":
    for k in (P if sys.argv[1] == "all" else sys.argv[1:]): main(k)
