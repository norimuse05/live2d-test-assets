#!/usr/bin/env python3
"""12/25夜の差し替え「腕上げ と グーパー」（2026-12-15 せい決定: 小さい動きは単体で出さず、大きい動きの2個目に）
-> production/shorts/daily/20261225-arm-grip(-v3).mp4（1080x1920・30fps、v5型）
  1) 腕を前に上げる×4（第1本目 v3-2 本編 305.9〜330.0、上半身を大きく。冒頭から動いている）
  2) グーパー×4（第1本目の拡大窓用 2048 素材 04_wrists_grip-clean-2048、顔と両手を大きく。本編 282.5〜295.0）
音声は第1本目 v3-2 完成版（production/ep01-v3/ep01-assembled-v3-2.mp4）の同じ区間。0.3秒クロスフェード。
使い方: ENDCARD=3.5 python3 make-shorts-arm-grip.py（予約版 -v3）
締めの新しい型の見本: ENDCARD=3.5 ENDCARD_STYLE=v4 python3 make-shorts-arm-grip.py（-v4、最後のグーパー1往復を締めの下で続ける）"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import endcard
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(REPO, "reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4")
ZW = os.path.join(REPO, "reports/ep01-v3-zoom-windows/video/04_wrists_grip-clean-2048.mp4")  # ローカル秒 = 本編秒 − 242
AUD = os.path.join(REPO, "production/ep01-v3/ep01-assembled-v3-2.mp4")
PLAN = json.load(open(os.path.join(REPO, "production/ep01-v3/build/plan-v3.json")))
SUBS = [{"text": u[0], "start": u[1], "end": u[2]} for s in PLAN["subtitles"] for u in s["units"]]
NAME = "20261225-arm-grip"
A = (305.9, 330.0); G = (282.3, 295.0); XF = 0.3; FPS = 30; HERO_Y = 330
ARM_ONSETS, ARM_PER = [306.0, 312.0, 318.0, 324.0], 6.0
GRIP_LOCAL0 = 242.0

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

def subs(t0, t1, off):
    ev = []
    for s in SUBS:
        if t0 <= s["start"] < t1 - 0.15:
            lines = wrap(s["text"])
            for k in range(0, len(lines), 2):
                part = lines[k:k + 2]; n0 = sum(len(l) for l in lines[:k]); n1 = n0 + sum(len(l) for l in part); tot = sum(len(l) for l in lines)
                a = s["start"] + (s["end"] - s["start"]) * n0 / tot; b = s["start"] + (s["end"] - s["start"]) * n1 / tot
                ev.append((a - t0 + off, min(b, t1) - t0 + off, "Sub", "\\N".join(part)))
    return ev

def main():
    LA, LG = round(A[1] - A[0], 3), round(G[1] - G[0], 3)
    DUR = round(LA + LG - XF, 3); og = LA - XF
    ev = subs(*A, 0.0) + subs(*G, og)
    ev += [(o - A[0], o - A[0] + ARM_PER, "Digit", str(i + 1)) for i, o in enumerate(ARM_ONSETS)]
    ev += [(0, LA, "Side2", "腕を前に上げる"), (og, DUR, "Side2", "次は グーパー")]
    ev += [(0, DUR, "Title", "座ったまま 腕上げ と グーパー"), (0, DUR, "Title2", "腕上げ4回 → グーパー"),
           (0, DUR, "Foot", "セッちゃんのイス体操"), (0, DUR, "Foot2", "本編は 座ったまま全身10分"),
           (0, LA - XF, "Note", "肩が痛い方は、上がるところまで")]
    hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-shorts-daily-ep01.py")).read()
    hdr = hdr[hdr.index('"""[Script Info]') + 3: hdr.index('[Events]\nFormat')]
    hdr = hdr.replace("Style: Title,Noto Sans CJK JP,96,", "Style: Title,Noto Sans CJK JP,84,")
    hdr += ("Style: Side2,Noto Sans CJK JP,56,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,12,0,7,30,30,"
            f"{HERO_Y + 20},1\n")
    hdr += "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ass = os.path.join(HERE, "build", f"{NAME}.ass")
    ev = endcard.events(ev, DUR, promise="本編は 肩も足も 全身10分"); hdr = endcard.styles(hdr)
    open(ass, "w").write(hdr + "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    out = endcard.out_name(os.path.join(HERE, "daily", f"{NAME}.mp4"))
    fl = [f"[0:v]trim={A[0]}:{A[1]},setpts=PTS-STARTPTS,split[p][q];[q]crop=880:1080:520:0,hflip[f];[p][f]overlay=520:0,"
          f"crop=640:640:640:90,scale=1080:1080:flags=lanczos,fps={FPS},format=yuv420p[va]",
          f"[1:v]trim={G[0] - GRIP_LOCAL0}:{G[1] - GRIP_LOCAL0},setpts=PTS-STARTPTS,crop=760:760:644:260,hflip,scale=1080:1080:flags=lanczos,fps={FPS},format=yuv420p[vg]",
          f"[va][vg]xfade=transition=fade:duration={XF}:offset={og:.3f}[hero0]", endcard.hero("[hero0]", "[hero]", DUR, loop_from=(og + 8.7) if endcard.STYLE == "v4" else None),
          f"color=c=0x4A3626:s=1080x1920:r={FPS}:d={endcard.total(DUR)}[bg];[bg][hero]overlay=0:{HERO_Y},subtitles='{ass}',format=yuv420p[v]",
          f"[2:a]atrim=0:{LA},asetpts=PTS-STARTPTS[aa];[3:a]atrim=0:{LG},asetpts=PTS-STARTPTS[ag];"
          f"[aa][ag]acrossfade=d={XF},afade=t=out:st={DUR - 0.4}:d=0.4[a]"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-i", ZW, "-ss", str(A[0]), "-t", str(LA + 0.5), "-i", AUD, "-ss", str(G[0]), "-t", str(LG + 0.5), "-i", AUD, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                    "-t", str(endcard.total(DUR)), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    endcard.finish(out, DUR)
    print("wrote", out, endcard.total(DUR), "s")

if __name__ == "__main__":
    main()
