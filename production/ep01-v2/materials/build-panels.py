#!/usr/bin/env python3
"""assembly-plan.json のパネル出現表から、5グループ分のパネル動画を生成する。
各グループ: 1.5秒の予告（クリップ0フレーム＝青の静止）＋ 反復ごとに頭出しした
クリップ（5.0秒を周期に合わせて速度調整）。見出し帯を上に重ね、460x516で出力。
"""
import json, os, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(BASE, "assembly-plan.json")
OUTDIR = os.path.join(BASE, "assembly", "panels")
os.makedirs(OUTDIR, exist_ok=True)

CLIPS = {
    "ankle-front": os.path.join(BASE, "assets", "muscle-ankle-pump-front-v2.mp4"),
    "heel": os.path.join(BASE, "assets", "muscle-heel-raise-v3.4.mp4"),
    "knee": os.path.join(BASE, "assets", "muscle-knee-extension-v3.4.mp4"),
}
# 左脚用反転版は、焼き込みラベル「太ももの前」まで鏡像になっていたため、
# 元クリップのラベルを正しい向きで貼り直した修正版を使う（図形の向きは反転のまま）。
FLIPPED = os.path.join(BASE, "assets", "muscle-knee-extension-v3.4-flipped-label-fixed.mp4")
BAND = "/tmp/header-band.png"
FPS = 30
PREVIEW = 1.5

def groups(events):
    """連続する出現をグループ化（同じクリップ・反転で、次開始＝前開始＋周期）。"""
    gs, cur = [], []
    for e in events:
        if cur and (e["clip"] != cur[-1]["clip"] or e["flipped"] != cur[-1]["flipped"]
                    or abs(e["onset"] - (cur[-1]["onset"] + cur[-1]["period"])) > 0.05):
            gs.append(cur)
            cur = []
        cur.append(e)
    if cur:
        gs.append(cur)
    return gs

def build_group(idx, grp):
    clip = FLIPPED if grp[0]["flipped"] else CLIPS[grp[0]["clip"]]
    start = grp[0]["onset"] - grp[0]["preview"]
    end = grp[-1]["onset"] + grp[-1]["period"]
    n = len(grp)
    # フィルタグラフ: 予告（0フレーム静止）＋各反復（5秒を周期に圧縮）
    parts = []
    filters = []
    filters.append(f"[0:v]trim=start_frame=0:end_frame=1,loop=loop={int(PREVIEW*FPS)-1}:size=1,setpts=N/{FPS}/TB,format=yuv420p[prev]")
    parts.append("[prev]")
    for i, e in enumerate(grp):
        per = e["period"]
        filters.append(f"[0:v]setpts=PTS*{per}/5.0,trim=0:{per},setpts=PTS-STARTPTS,format=yuv420p[r{i}]")
        parts.append(f"[r{i}]")
    filters.append(f"{''.join(parts)}concat=n={1+n}:v=1:a=0,fps={FPS},scale=460:460,format=yuv420p[v]")
    filters.append("[v]pad=460:516:0:56:color=black[p]")
    filters.append("[p][1:v]overlay=0:0,format=yuv420p[out]")
    fc = ";".join(filters)
    out = os.path.join(OUTDIR, f"panel-group-{idx+1:02d}-{grp[0]['clip']}"
                       f"{'-flipped' if grp[0]['flipped'] else ''}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", clip, "-i", BAND,
           "-filter_complex", fc, "-map", "[out]", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-r", str(FPS), out]
    subprocess.run(cmd, check=True)
    dur = PREVIEW + sum(e["period"] for e in grp)
    print(f"group {idx+1}: {grp[0]['clip']}{' flipped' if grp[0]['flipped'] else ''} "
          f"{n} reps, {start:.2f}-{end:.2f}s, dur {dur:.2f}s -> {os.path.basename(out)}")
    return {"file": out, "start": round(start, 3), "end": round(end, 3)}

def main():
    with open(PLAN) as f:
        plan = json.load(f)
    gs = groups(plan["panels"])
    print(f"{len(gs)} groups from {len(plan['panels'])} appearances")
    meta = [build_group(i, g) for i, g in enumerate(gs)]
    with open(os.path.join(OUTDIR, "panels.json"), "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.join(OUTDIR, "panels.json"))

if __name__ == "__main__":
    main()
