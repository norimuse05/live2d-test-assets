#!/usr/bin/env python3
"""12/24夜「テレビを見ながら足首」の作り直し（make-shorts-legzoom.py と同じ2段構成）-> production/shorts/daily/20261224-tv-ankle-heel-zoom(-v3).mp4
素材は第3本目の字幕なし中間物（/tmp/build-cache/ep03、無ければ EP03_BUILD。作り方は build-ep.py の plan→build_audio→build_video）。
区間: [テレビの一言（ノリTTS 04f549d）を待機の上に] → つま先3回（107.2〜122.46）→ かかとの説明＋かかと3回（381.2〜405.9）。0.3秒クロスフェード。
一言の間も下段の横から見た足は動かしておく（冒頭から動きが見える）。
使い方: ENDCARD=3.5 python3 make-shorts-legzoom-ep03.py
2026-12-15 dot監査: 第3本目の足首の掛け声「下げて」が語の途中で切れていた（build-ep.py split_points が 1.085 秒で分割）。
  修正版は分割点 0.835 秒の音声（ea059cc 以降の build-ep.py で作り直した中間物）を使い、NAME=20261224-tv-ankle-heel-zoom-fix で書き出す:
  EP03_BUILD=<作り直した中間物> NAME=20261224-tv-ankle-heel-zoom-fix ENDCARD=3.5 python3 make-shorts-legzoom-ep03.py"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
import importlib.util
_s = importlib.util.spec_from_file_location("lz", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-legzoom.py"))
lz = importlib.util.module_from_spec(_s); _s.loader.exec_module(lz)
HERE, REPO, MAT, FPS, HERO_Y = lz.HERE, lz.REPO, lz.MAT, lz.FPS, lz.HERO_Y
B = os.environ.get("EP03_BUILD", "/tmp/build-cache/ep03")
VID, AUD = os.path.join(B, "ep03-main-silent.mp4"), os.path.join(B, "ep03-audio-norm.wav")
PL = json.load(open(os.path.join(REPO, "production/ep03/build/plan.json")))
CLIPMAP = {"ankle": "ankle-front", "heel": "heel"}
INTRO = (os.path.join(HERE, "voice-20261221", "intro-1224tv.wav"), "テレビを見ながら、足首を動かしましょう。")
SEGS = [(107.2, 122.46), (381.2, 405.9)]
NAME, TITLE, TITLE2, NOTE, FOOT2 = os.environ.get("NAME", "20261224-tv-ankle-heel-zoom"), "テレビを見ながら 足首", "つま先 → かかと 各3回", "イスの座面を持っても大丈夫", "本編は 膝をいたわる10分"
XF = 0.3
BUILD = lz.BUILD

def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def groups_in(t0, t1):
    out = []
    for g in PL["panels"]:
        if g["m"] not in CLIPMAP: continue
        c = CLIPMAP[g["m"]]; f, cd, cpk, clo = lz.CLIPS[c]
        ons = [o for o in g["onsets"] if t0 - 0.01 <= o and o + g["period"] <= t1 + 0.01]
        if ons: out.append({"clip": c, "onsets": ons, "period": g["period"], "peak_offset": cpk, "lower_offset": clo})
    return out

def seg_hero(i, src_t0, L, groups, preview_clip=None):
    """1区間の主役（1080x1080: 上段=正面ひざ下、下段=横から＋矢印）と、区間内の矢印リスト（区間の頭が0）"""
    if preview_clip:  # 一言の間: 下段は動きを繰り返し見せる（矢印・カウントなし）
        f = lz.CLIPS[preview_clip][0]
        run_ = ["-stream_loop", "-1", "-i", os.path.join(MAT, f)]
        pt = os.path.join(BUILD, f"tv-panel-{i}.mp4")
        lz.run(run_ + ["-vf", f"fps={FPS},crop=800:400:0:320,scale=1080:540:flags=lanczos,format=yuv420p", "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "14", pt])
        arrows = []
    else:
        pt, arrows = lz.panel_track(src_t0, src_t0 + L, groups)
    up, dn = os.path.join(BUILD, "arrow-up.png"), os.path.join(BUILD, "arrow-down.png")
    fl = [f"[0:v]trim={src_t0}:{src_t0 + L:.3f},setpts=PTS-STARTPTS,crop=600:300:660:680,scale=1080:540:flags=lanczos[top]",
          "[1:v]setpts=PTS-STARTPTS[bot]", "[top][bot]vstack[s0]"]
    lay = "[s0]"
    for k, (a, b, kind, clip) in enumerate(arrows):
        fl.append(f"{lay}[{2 if kind == 'up' else 3}:v]overlay={lz.ARROW_X[clip] - 100}:{540 + 120}:enable='between(t,{a:.3f},{b - 0.04:.3f})'[s{k + 1}]"); lay = f"[s{k + 1}]"
    fl.append(f"{lay}fps={FPS},format=yuv420p[out]")
    out = os.path.join(BUILD, f"tv-hero-{i}.mp4")
    lz.run(["-i", VID, "-i", pt, "-loop", "1", "-i", up, "-loop", "1", "-i", dn, "-filter_complex", ";".join(fl), "-map", "[out]",
            "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "14", "-r", str(FPS), out])
    return out, arrows

def main():
    lz.arrow(os.path.join(BUILD, "arrow-up.png"), True, (0xE5, 0x39, 0x35, 255)); lz.arrow(os.path.join(BUILD, "arrow-down.png"), False, (0x1E, 0x6F, 0xD9, 255))
    d = dur(INTRO[0]); L0 = round(0.4 + d + 0.5 + 0.2, 3)
    heroes, ev, off, aparts = [], [], 0.0, []
    h, _ = seg_hero(0, 2.0, L0, [], preview_clip="ankle-front"); heroes.append((h, L0))
    ev += [(e[0] + off, e[1] + off, e[2], e[3]) for e in [(0.4, 0.4 + d, "Sub", "\\N".join(lz.wrap(INTRO[1])))]]
    aparts.append(("say", L0)); off += L0 - XF
    lab = {"ankle-front": "つま先を上げる", "heel": "かかとを上げる"}
    for i, (t0, t1) in enumerate(SEGS, 1):
        L = round(t1 - t0, 3); gs = groups_in(t0, t1)
        h, arrows = seg_hero(i, t0, L, gs); heroes.append((h, L))
        for s in PL["subtitles"]:
            if t0 <= s["start"] < t1 - 0.15:
                lines = lz.wrap(s["text"])
                for k in range(0, len(lines), 2):
                    part = lines[k:k + 2]; n0 = sum(len(x) for x in lines[:k]); n1 = n0 + sum(len(x) for x in part); tot = sum(len(x) for x in lines)
                    a = s["start"] + (s["end"] - s["start"]) * n0 / tot; b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                    ev.append((a - t0 + off, min(b, t1) - t0 + off, "Sub", "\\N".join(part)))
        n = 0
        for a, b, kind, clip in arrows:
            if kind == "up":
                n += 1; per = [g for g in gs if g["clip"] == clip][0]["period"]; ev.append((a + off, a + per + off, "Digit", str(n)))
        if arrows: ev.append((max(0, arrows[0][0] - 1.5) + off, arrows[-1][1] + off, "Side", f"横から見ると　{lab[arrows[0][3]]}"))
        aparts.append(("ep", t0, L)); off += L - (XF if i < len(SEGS) else 0)
    DUR = round(off, 3)
    ev += [(0, DUR, "Title", TITLE), (0, DUR, "Title2", TITLE2), (0, DUR, "Foot", "セッちゃんのイス体操"), (0, DUR, "Foot2", FOOT2), (0, DUR, "Note", NOTE)]
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat')]
    hdr = hdr.replace("Style: Digit,Noto Sans CJK JP,280,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,3,0,40,524,1",
                      f"Style: Digit,Noto Sans CJK JP,260,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,9,0,40,{HERO_Y + 10},1")
    hdr += ("Style: Side,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,"
            f"{HERO_Y + 540 + 20},1\n")
    hdr += "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ass = os.path.join(BUILD, f"{NAME}.ass")
    ev = endcard.events(ev, DUR); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{lz.ass_time(a)},{lz.ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    ins, fl = [], []
    for k, (h, L) in enumerate(heroes): ins += ["-i", h]
    ins += ["-i", INTRO[0]]; ia = len(heroes)
    for t0, L in [(p[1], p[2]) for p in aparts if p[0] == "ep"]: ins += ["-ss", str(t0), "-t", f"{L + 0.5:.3f}", "-i", AUD]
    vl = "[0:v]"; o = 0.0
    for k in range(1, len(heroes)):
        o += heroes[k - 1][1] - XF
        fl.append(f"{vl}[{k}:v]xfade=transition=fade:duration={XF}:offset={o:.3f}[vx{k}]"); vl = f"[vx{k}]"
    fl.append(f"[{ia}:a]aresample=48000,aformat=channel_layouts=mono,adelay=400,apad,atrim=0:{L0:.3f},asetpts=PTS-STARTPTS[a0]")
    for k, (t0, L) in enumerate([(p[1], p[2]) for p in aparts if p[0] == "ep"], 1):
        fl.append(f"[{ia + k}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono[a{k}]")
    al = "[a0]"
    for k in range(1, len(heroes)):
        fl.append(f"{al}[a{k}]acrossfade=d={XF}[ax{k}]"); al = f"[ax{k}]"
    fl.append(f"{vl}null[hero0]"); fl.append(endcard.hero("[hero0]", "[hero]", DUR))
    fl.append(f"color=c=0x4A3626:s=1080x1920:r={FPS}:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]")
    fl.append(f"{al}afade=t=out:st={DUR - 0.4}:d=0.4[a]")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{NAME}.mp4"))
    lz.run(ins + ["-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]", "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium",
                  "-crf", "18", "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    main()
