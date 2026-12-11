#!/usr/bin/env python3
"""plan-ep02.json の映像を区間ごとに書き出してつなぐ -> build/ep02-main-silent.mp4（1920x1080・30fps）
と、右上の窓（動かし方の見本）-> build/windows/window-NN.mp4
- E（第1本目本編）の区間は x=520〜1400 の帯だけ水平反転（背景はこの帯で左右対称なので、人物だけ鏡映しと同等）
- C（Codex 第2本目）は鏡映し済みなのでそのまま
- 伸び縮み（深呼吸 8→10秒、肩回し 4→5秒/周、腕上げ 8→6秒）はフレームの複製・間引き（fps フィルタ）
- 肩回しの窓は第1本目の窓素材を水平反転（窓の中も本体と同じ向きにそろえる）、ゆっくり版は ×2 をフレーム混合で
引数: --only TAG（その tag の区間だけ書き直す）"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build")
PLAN = json.load(open(os.path.join(BUILD, "plan-ep02.json")))
SEG = os.path.join(BUILD, "segments"); WIN = os.path.join(BUILD, "windows")
FPS = 30
XF = 0.5
BAND_X, BAND_W = 520, 880
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def run(args):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, check=True)

def frames(a, d):
    return round((a + d) * FPS) - round(a * FPS)

def segment(i, v):
    out = os.path.join(SEG, f"seg-{i:03d}.mp4")
    n = frames(v["start"], v["dur"])
    src = os.path.join(REPO, v["src"])
    if v.get("freeze"):
        chain = f"trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={v['dur'] + 1}"
        ss = ["-ss", f"{v['in']:.3f}"]
    else:
        k = v["dur"] / (v["out"] - v["in"])
        chain = f"trim=0:{v['out'] - v['in']:.4f},setpts=(PTS-STARTPTS)*{k:.6f},fps={FPS}"
        ss = ["-ss", f"{v['in']:.4f}"]
    if v["mirror"]:
        chain += f",split[a][b];[b]crop={BAND_W}:1080:{BAND_X}:0,hflip[f];[a][f]overlay={BAND_X}:0"
    extra = []
    if v.get("xfade_from"):  # 前の区間の最後の絵を XF 秒で溶かす（E と新モデルの構えの違いをなじませる仮対処）
        fs, ft, fm = v["xfade_from"]; xf = v.get("xf", XF)
        chain = "[0:v]" + chain + "[m];[1:v]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,"
        chain += (f"split[c][d];[d]crop={BAND_W}:1080:{BAND_X}:0,hflip[g];[c][g]overlay={BAND_X}:0," if fm else "")
        chain += (f"format=rgba,tpad=stop_mode=clone:stop_duration={xf + 0.1},trim=0:{xf},"
                  f"fade=t=out:st=0:d={xf}:alpha=1[o];[m][o]overlay=0:0:eof_action=pass")
        extra = ["-ss", f"{ft:.4f}", "-i", os.path.join(REPO, fs)]
    chain += ",format=yuv420p"
    run(ss + ["-i", src] + extra + ["-filter_complex", chain, "-frames:v", str(n), "-r", str(FPS),
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", out])
    return out

def band(text, path):
    im = Image.new("RGBA", (460, 56), (48, 66, 47, 235)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 36, index=0); bb = d.textbbox((0, 0), text, font=f)
    d.text(((460 - (bb[2] - bb[0])) / 2 - bb[0], (56 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill="white")
    im.save(path)

def window(i, w, band_png):
    out = os.path.join(WIN, f"window-{i + 1:02d}-{w['kind']}.mp4")
    dur = w["end"] - w["start"]; n = frames(w["start"], dur)
    x, y, cw, ch = w["crop"]
    src = os.path.join(REPO, w["src"])
    k = dur / (w["src_out"] - w["src_in"])
    if w["kind"] == "neck":   # 本体と同じクリップ（鏡映し済み）から切り出すだけ。拡大で首の振幅は変えない
        chain = (f"[0:v]trim={w['src_in']}:{w['src_out']},setpts=PTS-STARTPTS,crop={cw}:{ch}:{x}:{y},"
                 f"scale=460:460:flags=lanczos")
        inputs = ["-i", src, "-i", band_png]; bi = 1
    else:                     # 第1本目の窓素材＋矢印 → 反転（本体の鏡映しとそろえる）→ 時間を合わせる
        chain = (f"[0:v]trim={w['src_in']}:{w['src_out']},setpts=PTS-STARTPTS[s];[1:v]format=rgba,colorchannelmixer=aa=0[ov];"
                 f"[s][ov]overlay=0:0:shortest=1,crop={cw}:{ch}:{x}:{y},hflip,scale=460:460:flags=lanczos,"
                 f"setpts=PTS*{k:.6f}")
        chain += (",minterpolate=fps=30:mi_mode=blend" if k > 1.5 else f",fps={FPS}")
        inputs = ["-i", src, "-loop", "1", "-i", os.path.join(REPO, w["overlay"]), "-i", band_png,
                  "-i", os.path.join(WIN, f"arrow-{w['arrow']}.png")]; bi = 2
    chain += (f",fps={FPS},tpad=stop_mode=clone:stop_duration=2,trim=end_frame={n},setpts=PTS-STARTPTS,"
              f"pad=460:516:0:56[p];[p][{bi}:v]overlay=0:0")
    chain += (f"[q];[q][3:v]overlay=0:0,format=yuv420p[out]" if w["kind"] == "shoulder" else ",format=yuv420p[out]")
    run(inputs + ["-filter_complex", chain, "-map", "[out]", "-frames:v", str(n), "-r", str(FPS),
                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out])
    return {"file": os.path.relpath(out, REPO), "start": w["start"], "end": w["end"], "kind": w["kind"]}

def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    os.makedirs(SEG, exist_ok=True); os.makedirs(WIN, exist_ok=True)
    segs = []
    for i, v in enumerate(PLAN["video"]):
        p = os.path.join(SEG, f"seg-{i:03d}.mp4")
        if only is None or only in v["tag"] or not os.path.exists(p):
            segment(i, v)
        segs.append(p)
    lst = os.path.join(BUILD, "segments.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
    out = os.path.join(BUILD, "ep02-main-silent.mp4")
    run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    band_png = os.path.join(WIN, "band-window.png"); band("動かし方の見本", band_png)
    crop = next(w["crop"] for w in PLAN["windows"] if w["kind"] == "shoulder")
    subprocess.run(["python3", os.path.join(HERE, "scripts", "make-shoulder-arrows.py"), json.dumps(crop)], check=True)
    meta = [window(i, w, band_png) for i, w in enumerate(PLAN["windows"])]
    json.dump(meta, open(os.path.join(BUILD, "windows.json"), "w"), indent=1, ensure_ascii=False)
    d = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    print(f"main frames {d} (plan {round(PLAN['total'] * FPS)}), windows {len(meta)}")

if __name__ == "__main__":
    main()
