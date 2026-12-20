#!/usr/bin/env python3
"""第7本目（クリスマススペシャル）の背景小物 -> production/ep07/materials/xmas-props-1920.png（1920x1080 透過）
既存背景 v2.1-b のフラットな色味に合わせた、窓の十字に掛けるリースと、鉢植えの右の床に置く小さなツリー。
人物の動く帯（x=520〜1400）・右上のパネル（x1420〜1880, y40〜556）・字幕（下中央）にかからない位置。本編の最後に全編重ねる。"""
import math, os
from PIL import Image, ImageDraw
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
S = 4  # 4倍で描いて縮める（ふちを滑らかに）
im = Image.new("RGBA", (1920 * S, 1080 * S), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
GREEN, GREEN2, RED, GOLD, TRUNK = (0x4E, 0x6B, 0x43, 255), (0x3E, 0x58, 0x36, 255), (0xB0, 0x3A, 0x2E, 255), (0xD9, 0xB4, 0x5A, 255), (0x5A, 0x3E, 0x2A, 255)
def c(x, y, r, col): g.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=col)
# リース（窓の十字の中心 230,355）: 葉の玉を輪に並べ、赤い実とリボン
cx, cy, R = 230, 355, 52
for k in range(28):
    a = 2 * math.pi * k / 28; c(cx + R * math.cos(a), cy + R * math.sin(a), 17, GREEN if k % 2 else GREEN2)
for k in range(7):
    a = 2 * math.pi * k / 7 + 0.3; c(cx + R * math.cos(a), cy + R * math.sin(a), 6, RED)
g.polygon([((cx - 4) * S, (cy + R) * S), ((cx - 30) * S, (cy + R - 16) * S), ((cx - 30) * S, (cy + R + 16) * S)], fill=RED)
g.polygon([((cx + 4) * S, (cy + R) * S), ((cx + 30) * S, (cy + R - 16) * S), ((cx + 30) * S, (cy + R + 16) * S)], fill=RED)
g.polygon([((cx - 4) * S, (cy + R) * S), ((cx - 16) * S, (cy + R + 40) * S), ((cx - 4) * S, (cy + R + 36) * S)], fill=RED)
g.polygon([((cx + 4) * S, (cy + R) * S), ((cx + 16) * S, (cy + R + 40) * S), ((cx + 4) * S, (cy + R + 36) * S)], fill=RED)
c(cx, cy + R, 8, (0x8E, 0x2C, 0x23, 255))
# ツリー（鉢植えの右、床 y=890 に立つ。人物の帯 x=520 より左）: 3段の三角、鉢、星、玉飾り
tx, base = 445, 892
g.rectangle([(tx - 26) * S, (base - 34) * S, (tx + 26) * S, base * S], fill=RED)
g.rectangle([(tx - 7) * S, (base - 46) * S, (tx + 7) * S, (base - 34) * S], fill=TRUNK)
for i, (w, y0, y1) in enumerate([(62, 838, 760), (50, 790, 720), (36, 742, 676)]):
    g.polygon([((tx - w) * S, y0 * S), ((tx + w) * S, y0 * S), (tx * S, y1 * S)], fill=GREEN if i % 2 == 0 else GREEN2)
for x, y, col in [(tx + dx, y, col) for dx, y, col in [(-22, 822, GOLD), (26, 812, RED), (-8, 776, RED), (16, 760, GOLD), (0, 726, GOLD), (-16, 805, RED)]]:
    c(x, y, 6, col)
star = [(tx + 15 * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), 668 + 15 * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
g.polygon([(x * S, y * S) for x, y in star], fill=GOLD)
out = os.path.join(REPO, "production/ep07/materials/xmas-props-1920.png")
im.resize((1920, 1080), Image.LANCZOS).save(out); print(out)
