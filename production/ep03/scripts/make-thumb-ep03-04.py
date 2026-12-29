#!/usr/bin/env python3
"""第3本目・第4本目サムネイル（1280x720）。型・色・書体は第2本目（production/ep02/thumbnail/make-thumb-ep02.py）と同じ:
左に文字（上「座ったまま」・大きいテーマ語・若草色バッジ「10分」）、右に全身（PC描画・鏡映し済みの1コマを背景との差で切り抜き）。
使い方: python3 make-thumb-ep03-04.py ep03|ep04|ep05|ep06|ep07|ep09|ep10 -> production/<ep>/thumbnail/thumb-<ep>-A.png（＋320px版）"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BG = os.path.join(REPO, "refs/background/bg-livingroom-v2.1-b.png")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
if not os.path.exists(FONT): FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CREAM, DARK, LEAF = (0xF7, 0xF3, 0xE9), (0x2F, 0x42, 0x30), (0xBC, 0xDD, 0x88)
EP = sys.argv[1]
P = {  # 素材, 秒, 切り抜く横の範囲, テーマ語の行（文字, 大きさ）
    "ep03": ("reports/ep03-motion/video/knee-right-6s-1080p.mp4", 2.5, (560, 1500), [("膝を", 196), ("いたわる", 136)]),
    "ep04": ("reports/ep04-motion/video/backstretch-9s-1080p.mp4", 4.5, (640, 1300), [("朝起きて", 150), ("すぐ", 180)]),
    # 第5本目: 傾き途中の0.9秒。1.5秒以降は上げた手が絵の枠（y=36）で切れる
    "ep05": ("reports/ep05-motion/clips/sidebend-right-arm-10s.mp4", 0.9, (600, 1380), [("腰まわりを", 140), ("ゆっくり", 170)]),
    # 第6本目: 背伸びの上げ切り（4.5秒、第4本目と同じ素材・同じ時刻）
    "ep06": ("reports/ep04-motion/video/backstretch-9s-1080p.mp4", 4.5, (640, 1300), [("背中と", 170), ("姿勢", 196)]),
    # 第7本目（クリスマス）: ボールを押した瞬間（2.5秒）。ボール・光・効果線ごと切り抜く
    "ep07": ("reports/ep07-ball/ball-press-6s.mp4", 2.5, (600, 1380), [("手と指を", 150), ("動かす", 180)]),
    # 第9本目（足の裏）: かかとを上げ切ったところ（3.0秒）。足元まで全身
    "ep09": ("reports/ep03-motion/video/heel-raise-6s-1080p.mp4", 3.0, (600, 1380), [("足の裏を", 170), ("動かす", 180)]),
    # 第10本目（総まとめ）: 肩をすくめて上げ切ったところ。商品・PRはサムネに入れない（イスは描いた絵のまま）
    "ep10": ("reports/ep02-motion/08-idle-neck-shrug/shrug-normal-6s-1080p.mp4", 2.2, (600, 1380), [("今までの", 150), ("おさらい", 180)]),
}[EP]
OUTD = os.path.join(REPO, "production", EP, "thumbnail")

def main():
    src, t, (x0, x1), lines = P
    fp = os.path.join(OUTD, "frame.png")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(REPO, src), "-frames:v", "1", fp], check=True)
    f = np.asarray(Image.open(fp).convert("RGB"), float); bg = np.asarray(Image.open(BG).convert("RGB"), float)
    a = np.clip((np.abs(f - bg).max(2) - 8) / 22, 0, 1); a[:, :x0] = 0; a[:, x1:] = 0
    p = Image.fromarray(np.dstack([f, a * 255]).astype(np.uint8), "RGBA"); p = p.crop(p.getbbox())
    os.remove(fp)
    W, H = 1280, 720
    can = Image.new("RGB", (W, H), CREAM)
    s = min((H - 20) / p.height, 640 / p.width); p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    can.paste(p, (W - p.width - 30, H - p.height), p)
    d = ImageDraw.Draw(can)
    d.text((60, 40), "座ったまま", font=ImageFont.truetype(FONT, 92, index=0), fill=DARK)
    def lay(k, draw=False):  # テーマ語を倍率 k で並べ、下端を返す
        y = 182
        for tx, sz in lines:
            fnt = ImageFont.truetype(FONT, int(sz * k), index=0); bb = d.textbbox((48, y), tx, font=fnt)
            if draw: d.text((48, y - (bb[1] - y)), tx, font=fnt, fill=DARK)
            y = y + (bb[3] - bb[1]) + 22
        return y
    k = 1.0
    while lay(k) > 524: k -= 0.02
    y = lay(k, True)
    bx, by, bw, bh = 56, 540, 320, 150
    assert y <= by - 6, y
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=32, fill=LEAF)
    fnt = ImageFont.truetype(FONT, 120, index=0); bb = d.textbbox((0, 0), "10分", font=fnt)
    d.text((bx + (bw - (bb[2] - bb[0])) / 2 - bb[0], by + (bh - (bb[3] - bb[1])) / 2 - bb[1]), "10分", font=fnt, fill=DARK)
    if EP == "ep07":  # クリスマス色のアクセント: 上の赤い帯と、背景小物のリース（宗教色なし）
        d.rectangle((0, 0, W, 14), fill=(0xB0, 0x3A, 0x2E))
        pr = Image.open(os.path.join(REPO, "production/ep07/materials/xmas-props-1920.png")).crop((150, 275, 310, 455))
        pr = pr.resize((int(pr.width * 0.75), int(pr.height * 0.75)), Image.LANCZOS); can.paste(pr, (560, 30), pr)
    out = os.path.join(OUTD, f"thumb-{EP}-A.png"); can.save(out)
    can.resize((320, 180), Image.LANCZOS).save(os.path.join(OUTD, f"thumb-{EP}-A-320.png"))
    print("wrote", out, "text bottom", y, "badge", by + bh)

if __name__ == "__main__":
    main()
