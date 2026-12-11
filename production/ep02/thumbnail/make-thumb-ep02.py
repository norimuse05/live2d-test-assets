#!/usr/bin/env python3
"""第2本目サムネイル（1280x720）-> production/ep02/thumbnail/thumb-ep02-A.png
型: 第1本目A案（左に文字・右に全身）。channel-docs/thumbnail-spec.md / typography-spec.md 準拠。
人物: 肩回し×3（07 slow-front、鏡映し済み）の1コマを、背景 bg-livingroom-v2.1-b との差で切り抜く。
文字: 「座ったまま」「肩と首」＋若草色バッジ「10分」（濃緑文字）。色は クリーム #F7F3E9・濃緑 #2F4230・若草 #BCDD88 の3色。"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(REPO, "reports/ep02-motion/07-shoulder-x3-v2/slow-front-8s-1080p.mp4")
BG = os.path.join(REPO, "refs/background/bg-livingroom-v2.1-b.png")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
if not os.path.exists(FONT): FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
T = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
CREAM, DARK, LEAF = (0xF7, 0xF3, 0xE9), (0x2F, 0x42, 0x30), (0xBC, 0xDD, 0x88)

def frame():
    p = os.path.join(HERE, "frame.png")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(T), "-i", SRC, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")

def cutout(im):
    f = np.asarray(im, float); bg = np.asarray(Image.open(BG).convert("RGB"), float)
    d = np.abs(f - bg).max(2)
    a = np.clip((d - 8) / 22, 0, 1)            # 境界はなだらかに
    a[:, :640] = 0; a[:, 1300:] = 0            # 人物とイスの外（時計など）は捨てる
    rgba = np.dstack([f, a * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    return out.crop(out.getbbox())

def main():
    W, H = 1280, 720
    can = Image.new("RGB", (W, H), CREAM)
    p = cutout(frame())
    s = (H - 20) / p.height; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    can.paste(p, (W - p.width - 40, H - p.height), p)
    d = ImageDraw.Draw(can)
    def text(t, size, xy, fill):
        f = ImageFont.truetype(FONT, size, index=0); d.text(xy, t, font=f, fill=fill)
        return d.textbbox(xy, t, font=f)
    text("座ったまま", 92, (60, 70), DARK)
    b = text("肩と首", 196, (48, 190), DARK)
    # 若草色バッジ「10分」（テーマ語より一段大きい数字）
    bx, by, bw, bh = 56, 470, 400, 196
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=36, fill=LEAF)
    f = ImageFont.truetype(FONT, 160, index=0); bb = d.textbbox((0, 0), "10分", font=f)
    d.text((bx + (bw - (bb[2] - bb[0])) / 2 - bb[0], by + (bh - (bb[3] - bb[1])) / 2 - bb[1]), "10分", font=f, fill=DARK)
    out = os.path.join(HERE, "thumb-ep02-A.png"); can.save(out)
    can.resize((320, 180), Image.LANCZOS).save(os.path.join(HERE, "thumb-ep02-A-320.png"))
    print("wrote", out)

if __name__ == "__main__":
    main()
