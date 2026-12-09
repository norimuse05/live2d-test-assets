#!/usr/bin/env python3
"""首の窓（460×460）用の矢印を作る（v3-2、ノリ reassembly-note-v32.md）。
Codex の short-arc は頭頂の上で小さく（460px 表示で約15px）、髪に重なって見えなかった。
頭の横（頬の高さ）のクリーム地に、下へふくらむ弧＋矢印の頭を大きく描く。
向き: 本編の顔の位置を実測すると、1組目は最初に画面右へ、2組目は最初に画面左へ動く。
→ g1 は矢印の頭を右端、g2 は左端（同じ場所で向きだけ反転）。色は Codex 素材と同じ #255B68。
出力: build/overlays/neck-arrow-g1.png, neck-arrow-g2.png（460×460 透過、窓の中身に縮小後に重ねる）"""
import os, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "build", "overlays"); os.makedirs(OUT, exist_ok=True)
S = 4                                   # 4倍で描いて縮小（縁を滑らかに）
X0, X1, Y, SAG = 10, 102, 178, 26       # 弧の左右端・端の高さ・下へのふくらみ（460px 座標）
W, HEAD = 9, 30                         # 線の太さ・矢印の頭の大きさ
COL = (0x25, 0x5B, 0x68, 235)
def arc_pts(n=60):
    pts = []
    for i in range(n + 1):
        t = i / n; x = X0 + (X1 - X0) * t; y = Y + SAG * 4 * t * (1 - t)
        pts.append((x, y))
    return pts
def make(head_at_right, path):
    im = Image.new("RGBA", (460 * S, 460 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = arc_pts()
    if head_at_right: tip, prev = pts[-1], pts[-6]
    else: tip, prev = pts[0], pts[5]
    body = pts[:-4] if head_at_right else pts[4:]
    # 白い縁取り → 本体（背景が明るくても暗くても読める）
    for w, c in ((W + 6, (255, 255, 255, 220)), (W, COL)):
        d.line([(x * S, y * S) for x, y in body], fill=c, width=w * S, joint="curve")
    ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
    def tri(size):
        p1 = (tip[0] + math.cos(ang) * size * 0.35, tip[1] + math.sin(ang) * size * 0.35)
        p2 = (tip[0] + math.cos(ang + 2.5) * size * 0.75, tip[1] + math.sin(ang + 2.5) * size * 0.75)
        p3 = (tip[0] + math.cos(ang - 2.5) * size * 0.75, tip[1] + math.sin(ang - 2.5) * size * 0.75)
        return [(x * S, y * S) for x, y in (p1, p2, p3)]
    d.polygon(tri(HEAD + 7), fill=(255, 255, 255, 220)); d.polygon(tri(HEAD), fill=COL)
    im.resize((460, 460), Image.LANCZOS).save(path)
make(True, os.path.join(OUT, "neck-arrow-g1.png"))
make(False, os.path.join(OUT, "neck-arrow-g2.png"))
print("wrote neck-arrow-g1/g2.png")
