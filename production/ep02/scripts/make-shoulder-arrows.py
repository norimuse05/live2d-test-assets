#!/usr/bin/env python3
"""肩回し窓用の大きい方向矢印（460x516、窓の見出し帯込みの座標）-> build/windows/arrow-front.png / arrow-back.png
向きは第1本目の窓矢印（overlays/03_shoulders-g1-integrated.svg、g1=前回し）の軌跡から:
  反転前の画面左の肘は「下で内側へ→上で外側へ」（画面上で反時計回り）。左右対称の動きなので反転後も
  画面左の肘＝反時計回り、画面右の肘＝時計回り。後ろ回しはその逆。
肘の位置は窓の切り出し（build-plan-ep02.py の SHOULDER_WIN["crop"]）から計算する。"""
import math, os, sys, json
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "build", "windows")
ELBOW_2048 = (711, 732)  # g1 軌跡の中心（反転前・画面左の肘）
COL, EDGE = (255, 140, 0, 255), (255, 255, 255, 255)

def elbows(crop):
    x, y, w, h = crop; s = 460 / w
    ex = (ELBOW_2048[0] - x) * s; ey = (ELBOW_2048[1] - y) * s + 56
    return [(ex, ey), (460 - ex, ey)]  # 反転後も左右対称

def arc_arrow(d, c, rx, ry, ccw, width=9):
    """楕円をほぼ一周（上の頂点で矢じり）。ccw=True なら画面上で反時計回り"""
    pts = []
    # 角度は画面座標（y 下向き）。上の頂点 = -90°。矢じりは上の頂点に置き、そこへ向かって進む
    span = 300
    for i in range(0, span + 1, 3):
        a = math.radians(-90 + (i - span) if not ccw else -90 - (i - span))
        pts.append((c[0] + rx * math.cos(a), c[1] + ry * math.sin(a)))
    d.line(pts, fill=EDGE, width=width + 6, joint="curve")
    d.line(pts, fill=COL, width=width, joint="curve")
    # 矢じり（上の頂点で、進む向き＝ccw なら画面左向き）
    tip = (c[0] + (-1 if ccw else 1) * 14, c[1] - ry)
    back = (c[0] + (1 if ccw else -1) * 12, c[1] - ry)
    tri = [tip, (back[0], back[1] - 16), (back[0], back[1] + 16)]
    d.polygon(tri, fill=COL, outline=EDGE)
    d.line(tri + [tri[0]], fill=EDGE, width=3)

def main(crop):
    os.makedirs(OUT, exist_ok=True)
    (lx, ly), (rx_, ry_) = elbows(crop)
    for name, front in (("front", True), ("back", False)):
        im = Image.new("RGBA", (460, 516), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        # 前回し: 画面左の肘＝反時計回り、画面右＝時計回り（後ろ回しは逆）
        arc_arrow(d, (lx, ly), 46, 36, ccw=front)
        arc_arrow(d, (rx_, ry_), 46, 36, ccw=not front)
        im.save(os.path.join(OUT, f"arrow-{name}.png"))
    print("elbows", round(lx), round(ly), round(rx_), round(ry_))

if __name__ == "__main__":
    main(json.loads(sys.argv[1]) if len(sys.argv) > 1 else (594, 340, 860, 860))
