#!/usr/bin/env python3
"""右上 460×516（見出し帯56＋本体460）の重ね素材を作る。位置は x=1420, y=40（v2 パネルと同じ）。
(A) 筋肉パネル: 見出し「今ここを使ってます」。予告1.5秒（0フレーム＝青の静止）＋反復ごとに頭出し。
    素材の位相（上げ・保持・下げ）が動きと同じときは等速のまま切るだけ（伸ばさない）。
    違うとき（足首後半でかかと上げ6秒素材を5秒周期に使う所だけ）は区間ごとに速度を合わせる（縮めるのみ）。
    膝の左脚は左右反転し、焼き込みラベル「太ももの前」だけ元の向きで、反転後の位置へ貼り直す（v3.4 と同じ処理）。
(B) 拡大窓: 見出し「動かし方の見本」。Codex の clean 動画＋矢印（肩・手首＝integrated、首＝short-arc）を
    2048 座標で重ねてから manifest の推奨切り取り→460 に縮小。予告は首等速・肩/手首 0.75倍（minterpolate で30fps化）。
出力: build/overlays/*.mp4 と build/overlays.json（file, start, end, kind）"""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build"); OUT = os.path.join(BUILD, "overlays")
os.makedirs(OUT, exist_ok=True)
PLAN = json.load(open(os.path.join(BUILD, "plan-v3.json")))
ZW = os.path.join(REPO, "reports/ep01-v3-zoom-windows")
MAT = os.path.join(HERE, "materials")
FPS = 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
# v3-1（2026-12-09 ノリ reassembly-note-v36.md）: 色を「上げ始めから赤」に直し、膝は骨盤を非表示にした版へ差し替え。
# タイミング（上げ・保持・下げ）は v3.5 と同じ。v3 版を作り直すときは PANELS=v3 を指定する。
if os.environ.get("PANELS") == "v3":
    CLIPS = {"ankle-front": ("muscle-ankle-pump-front-v3.mp4", 5.0, 1.5, 2.5),   # (file, dur, peak, lower)
             "heel": ("muscle-heel-raise-v3.5.mp4", 6.0, 2.0, 3.0),
             "knee": ("muscle-knee-extension-v3.5.mp4", 6.0, 2.0, 3.0)}
else:
    CLIPS = {"ankle-front": ("muscle-ankle-pump-front-v3.1.mp4", 5.0, 1.5, 2.5),
             "heel": ("muscle-heel-raise-v3.6.mp4", 6.0, 2.0, 3.0),
             "knee": ("muscle-knee-extension-v3.6.mp4", 6.0, 2.0, 3.0)}
LABEL_BOX = (22, 22, 510, 152)  # 膝素材（800px、v3.5・v3.6 とも同じ位置）の焼き込みラベル枠（緑 #3B5948 の範囲 26–505×26–147 を実測）+4px

def band(text, path):
    im = Image.new("RGBA", (460, 56), (0x2F, 0x42, 0x30, 255)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 36, index=0); bb = d.textbbox((0, 0), text, font=f)
    d.text(((460 - (bb[2] - bb[0])) / 2 - bb[0], (56 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill="white")
    im.save(path)
BAND_P = os.path.join(OUT, "band-panel.png"); band("今ここを使ってます", BAND_P)
BAND_W = os.path.join(OUT, "band-window.png"); band("動かし方の見本", BAND_W)

def run(cmd):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + cmd, check=True)

def flipped_knee():
    """膝 v3.5 の左脚用: 左右反転＋ラベルを元の向きで貼り直す"""
    out = os.path.join(OUT, CLIPS["knee"][0].replace(".mp4", "-flipped-label-fixed.mp4"))
    x0, y0, x1, y1 = LABEL_BOX
    run(["-i", os.path.join(MAT, CLIPS["knee"][0]), "-filter_complex",
         f"[0:v]split[a][b];[a]hflip[f];[b]crop={x1-x0}:{y1-y0}:{x0}:{y0}[lab];[f][lab]overlay={800-x1}:{y0}[v]",
         "-map", "[v]", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out])
    return out

def panel_group(i, g, kneeflip):
    f, cdur, cpeak, clower = CLIPS[g["clip"]]
    src = kneeflip if g["flipped"] else os.path.join(MAT, f)
    per, pk, lo = g["period"], g["peak_offset"], g["lower_offset"]
    fl = [f"[0:v]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,fps={FPS},tpad=stop_mode=clone:stop_duration={g['preview']},trim=0:{g['preview']},setpts=PTS-STARTPTS[pv]"]
    same = abs(cpeak - pk) < 1e-6 and abs(clower - lo) < 1e-6 and cdur >= per - 1e-6
    parts = ["[pv]"]
    for r in range(len(g["onsets"])):
        if same:
            fl.append(f"[0:v]trim=0:{per},setpts=PTS-STARTPTS,fps={FPS}[r{r}]")
        else:  # 区間ごとに速度を合わせる（上げ・保持・下げ）
            pieces = [(0, cpeak, pk), (cpeak, clower, lo - pk), (clower, cdur, per - lo)]
            labs = []
            for j, (a, b, d) in enumerate(pieces):
                fl.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{d/(b-a):.6f},fps={FPS}[r{r}p{j}]")
                labs.append(f"[r{r}p{j}]")
            fl.append(f"{''.join(labs)}concat=n=3:v=1:a=0[r{r}]")
        parts.append(f"[r{r}]")
    fl.append(f"{''.join(parts)}concat=n={len(parts)}:v=1:a=0,scale=460:460:flags=lanczos,pad=460:516:0:56[p];[p][1:v]overlay=0:0,format=yuv420p[out]")
    out = os.path.join(OUT, f"panel-{i+1:02d}-{g['clip']}{'-flipped' if g['flipped'] else ''}.mp4")
    run(["-i", src, "-i", BAND_P, "-filter_complex", ";".join(fl), "-map", "[out]",
         "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS), out])
    start = g["onsets"][0] - g["preview"]; end = g["onsets"][-1] + per
    return {"file": out, "start": round(start, 3), "end": round(end, 3), "kind": "panel",
            "retimed": (not same), "clip": g["clip"], "flipped": g["flipped"]}

# 推奨切り取りは「460px確認用の例」（handoff）。肩・手首は頭頂が切れるため、同じ大きさのまま上へ寄せる
CROP_Y = {"03_shoulders": 240, "04_wrists_grip": 250}

def window(i, w):
    scene = w["scene"]; c = dict(w["crop"])
    c["y"] = CROP_Y.get(scene, c["y"])
    # 首: v3-2 から Codex の short-arc（頭頂で小さく見えない）をやめ、make-neck-arrow.py の大きい矢印を縮小後に重ねる
    neck_big = scene == "02_neck" and os.environ.get("NECK_ARROW", "big") == "big"
    if neck_big:
        ov = os.path.join(ZW, "overlays", f"{scene}-g{w['group']}-head-only.png")  # 2048 側には何も足さない（下で透明化）
    else:
        ov = os.path.join(ZW, "overlays", f"{scene}-g{w['group']}-{'short-arc' if scene == '02_neck' else 'integrated'}.png")
    big = os.path.join(OUT, f"neck-arrow-g{w['group']}.png")
    dur = w["end"] - w["start"]
    speed = w["speed"]
    ovf = "format=rgba,colorchannelmixer=aa=0" if neck_big else "format=rgba"
    chain = (f"[0:v]trim={w['src_local']}:{w['src_local'] + w['src_dur']},setpts=PTS-STARTPTS[s];[1:v]{ovf}[ov];"
             f"[s][ov]overlay=0:0:shortest=1,crop={c['width']}:{c['height']}:{c['x']}:{c['y']},scale=460:460:flags=lanczos")
    if neck_big:
        chain += f"[sc];movie='{big}',loop=-1:1[ar];[sc][ar]overlay=0:0:shortest=1"
    if speed != 1.0:
        chain += f",setpts=PTS/{speed},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
    chain += (f",fps={FPS},tpad=stop_mode=clone:stop_duration=2,trim=0:{dur:.3f},setpts=PTS-STARTPTS,"
              f"pad=460:516:0:56[p];[p][2:v]overlay=0:0,format=yuv420p[out]")
    out = os.path.join(OUT, f"window-{i+1:02d}-{scene}-{w['kind']}.mp4")
    run(["-i", os.path.join(ZW, w["clean"]), "-loop", "1", "-i", ov, "-i", BAND_W, "-filter_complex", chain,
         "-map", "[out]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS), "-t", f"{dur:.3f}", out])
    return {"file": out, "start": w["start"], "end": w["end"], "kind": "window", "scene": scene, "type": w["kind"],
            "speed": speed, "src_local": w["src_local"], "overlay": os.path.basename(ov)}

def main():
    subprocess.run(["python3", os.path.join(HERE, "scripts", "make-neck-arrow.py")], check=True)
    kf = flipped_knee()
    meta = [panel_group(i, g, kf) for i, g in enumerate(PLAN["panels"])]
    meta += [window(i, w) for i, w in enumerate(PLAN["windows"])]
    for m in meta:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", m["file"]],
                                 capture_output=True, text=True).stdout)
        m["file_dur"] = round(d, 3)
        print(f"{m['kind']:6s} {os.path.basename(m['file']):45s} {m['start']:8.3f}-{m['end']:8.3f} ({m['end']-m['start']:.2f}s, file {d:.2f}s)")
    json.dump(meta, open(os.path.join(BUILD, "overlays.json"), "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    main()
