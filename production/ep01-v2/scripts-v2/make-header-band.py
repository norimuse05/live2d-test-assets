#!/usr/bin/env python3
"""パネル見出し帯（460x56、濃緑#2F4230＋白太字「今ここを使ってます」）を再作成。
v1 の /tmp/header-band.png は同梱されていないため、v1フレーム ck-357.0 の見た目に合わせて作り直した。"""
from PIL import Image, ImageDraw, ImageFont
import sys
im = Image.new("RGBA", (460, 56), (0x2F, 0x42, 0x30, 255))
d = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 36, index=0)
t = "今ここを使ってます"
bb = d.textbbox((0, 0), t, font=f)
d.text(((460 - (bb[2] - bb[0])) / 2 - bb[0], (56 - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill="white")
im.save(sys.argv[1])
