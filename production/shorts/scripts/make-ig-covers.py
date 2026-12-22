"""Instagram の表紙（プロフィール一覧の縦3:4＝1080x1440）を4枚作る。2026-12-22 reviews/instagram-20261222/decision-final.md
「表紙は動き最大コマ＋種目名大文字(3:4)」。元は production/shorts/instagram/*-ig.mp4 の1コマ（主役の映像の範囲だけ切り出し）。
使い方: python3 make-ig-covers.py  → production/shorts/instagram/cover-<key>.png"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(HERE, "instagram")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; BG = (0x4A, 0x36, 0x26)
# key: (動画, 秒, 主役の映像の y 範囲, 上の小さい行, 大きい行, 大きい数字を消す: (元にする秒, 範囲 x0,y0,x1,y1) or None)
# 大きい数字は表紙では意味が通らないので、数字の出ていないコマ（冒頭や締め）の同じ場所＝壁と床だけの所で上書きする
COVERS = {
    "1-intro": ("20261227-self-intro-ig.mp4", 5.75, (330, 1410), "はじめまして", "セッちゃんです", None),
    "2-heel": ("20261218-heel-swap-fix-ig.mp4", 2.0, (340, 1414), "座ったまま", "かかと上げ", (-0.6, (860, 345, 1080, 690))),
    "3-arms": ("20261219-arms-side-swap-fix-ig.mp4", 21.25, (330, 1410), "座ったまま", "腕を横に上げる", (0.1, (860, 1120, 1080, 1405))),
    "4-back": ("20261230-backstretch-fix-ig.mp4", 24.0, (330, 1410), "座ったまま", "背伸び", (0.1, (860, 1120, 1080, 1405))),
}

def text(dr, y, s, size, fill):
    f = ImageFont.truetype(FONT, size); w = dr.textlength(s, font=f)
    dr.text(((1080 - w) / 2, y), s, font=f, fill=fill, stroke_width=max(4, size // 14), stroke_fill=(0x30, 0x22, 0x18))

def frame(mp4, t, out):
    pos = ["-sseof", str(t)] if t < 0 else ["-ss", str(t)]
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + pos + ["-i", os.path.join(D, mp4), "-frames:v", "1", out], check=True)
    return Image.open(out).convert("RGB")

for key, (mp4, t, (y0, y1), small, big, patch) in COVERS.items():
    fr = frame(mp4, t, f"/tmp/ig-cover-{key}.png")
    if patch:
        pt, box = patch; fr.paste(frame(mp4, pt, f"/tmp/ig-cover-{key}-p.png").crop(box), box[:2])
    hero = fr.crop((0, y0, 1080, y1))
    room = 1440 - 310 - 60  # 題名の下〜一番下の1行の上
    if hero.height > room: hero = hero.resize((round(1080 * room / hero.height), room), Image.LANCZOS)
    im = Image.new("RGB", (1080, 1440), BG); top = 1440 - hero.height - 60
    im.paste(hero, ((1080 - hero.width) // 2, top)); dr = ImageDraw.Draw(im)
    size = 150 if len(big) <= 6 else 118
    text(dr, 40, small, 72, (0xFF, 0xE6, 0x00)); text(dr, 125, big, size, (255, 255, 255))
    text(dr, 1440 - 56, "セッちゃんのイス体操", 40, (255, 255, 255))
    out = os.path.join(D, f"cover-{key}.png"); im.save(out); print("wrote", out)
