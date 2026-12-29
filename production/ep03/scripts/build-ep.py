#!/usr/bin/env python3
"""第3本目・第4本目の組み立て（全編PC描画、鏡映し済み素材のみ）。
使い方（リポジトリ直下）: python3 production/ep03/scripts/build-ep.py ep03|ep04|ep05|ep06|ep07|ep09|ep10 [--plan-only]
- 第9本目（足の裏）: 確定版 production/ep09/script-ep09-final.md、声リスト production/ep09/voice-request.md。
- 第10本目（総まとめ＋イス）: 確定版 production/ep10/script-ep10-final.md、声リスト production/ep10/voice-request.md。冒頭とイス紹介にPR表記。
  新しい声（voice/ に置く）が無い行は仮の無音（v0）。既存の声は VOICE09。かかと・つま先・足踏みは左に「足元の見本」
  （同じクリップの膝から下を拡大、FOOTWIN）、かかと・つま先は右上に第3本目の筋肉パネル。
- 第6本目（背中と姿勢）: 確定版 production/ep06/script-ep06-final.md。prep()が下ごしらえ（build/prep/）を作る:
  声の前半切り出し、腕上げ（前）= 第1本目E 306〜312 を1.5倍速（4秒）＋人物帯の反転、肩回しの切替用の溶かし。
  追加声9行（s-add-01〜09）は voice/ に届くまで仮の無音（v0）。
- 第5本目（腰まわり）: 声が voice/ に無い行は、文字数からの見積もり秒の無音（build/placeholder/）で仮に通す（v0）。
  骨盤の前後は大きい矢印（前へ／後ろへ）を周期に合わせて重ねる（せいたろう判定）。
出力: production/<ep>/build/（plan.json・字幕・音声・映像）→ production/<ep>/<ep>-assembled-<VER>.mp4（VER 既定 v0）

- 声はノリの TTS（production/<ep>/voice/）。字幕の文言は TTS の読み文を表記に戻したもの（DISPLAY の置換）。
- 掛け声（上げてー、下げてー 等）は無音で区切り、各区切りの声の立ち上がりを動きの段（PHASE）に合わせる。
- 回し系（手首）は第1本目と同じ count-master の「いち、に、さん、し」を各回の頭に置く（×4.0、第2本目と同じ）。
- 小話は reviews/work-orders/week-20261214/small-talk-ep03-ep04.md。音声（s-talk<N>-<MM>.wav）が voice/ に無い間は
  見積もり秒の無音＋「小話（音声待ち）」の仮表示で通す（v0）。音声が届いたら同じコマンドで本番になる。
- 筋肉パネル（右上）は第1本目 v3-1 と同じ作り。鏡映しの扱いは panel-flip-table.md: 膝の右＝反転＋ラベル貼り直し、
  膝の左＝そのまま。足首・かかと（正面の両足）は左右対称なので反転しない（ラベルの向きを守るため）。
- 拡大窓（手首、第4本目）は ep04-motion の clean-2048（鏡映し済み）を x500,y330,1048角で切り、各組の1回目に出す。"""
import csv, json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EP = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
P = lambda *a: os.path.join(REPO, *a)
VOICE = P("production", EP, "voice"); BUILD = P("production", EP, "build"); os.makedirs(BUILD, exist_ok=True)
VER = os.environ.get("VER", "v0")
FPS, SR = 30, 48000
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
M3, M4, M2 = "reports/ep03-motion/video/", "reports/ep04-motion/video/", "reports/ep02-motion/"
IDLE = M3 + "idle-loop-8s-1080p.mp4"
CLIP = {"breath": M2 + "10-breath-arms-v2-2/breath-10s-1080p.mp4", "breath-cool": M2 + "10-breath-arms-v2-2/breath-cool-10s-1080p.mp4",
        "ankle": M3 + "ankle-toe-5s-1080p.mp4", "heel": M3 + "heel-raise-6s-1080p.mp4",
        "knee-r": M3 + "knee-right-6s-1080p.mp4", "knee-r-in": M3 + "knee-right-in-3s-1080p.mp4", "knee-r-out": M3 + "knee-right-out-3s-1080p.mp4",
        "knee-l": M3 + "knee-left-6s-1080p.mp4", "knee-l-in": M3 + "knee-left-in-3s-1080p.mp4", "knee-l-out": M3 + "knee-left-out-3s-1080p.mp4",
        "grip": M4 + "grip-4s-1080p.mp4", "wrist-r": M4 + "wrist-right-4s-1080p.mp4", "wrist-l": M4 + "wrist-left-4s-1080p.mp4",
        "wrist-in": M4 + "wrist-in-6s-1080p.mp4", "wrist-out": M4 + "wrist-out-3s-1080p.mp4",
        "stretch": M4 + "backstretch-9s-1080p.mp4", "march": M4 + "march-4s-1080p.mp4",
        "shrug": M2 + "08-idle-neck-shrug/shrug-normal-6s-1080p.mp4"}
M5 = "reports/ep05-motion/clips/"
CLIP.update({"pelvis": M5 + "pelvic-tilt-6s.mp4", "twist-r": M5 + "twist-right-10s.mp4", "twist-l": M5 + "twist-left-10s.mp4",
             "side-r": M5 + "sidebend-right-arm-10s.mp4", "side-l": M5 + "sidebend-left-arm-10s.mp4",
             "side-r-in": M5 + "sidebend-right-arm-in-3s.mp4", "side-r-out": M5 + "sidebend-right-arm-out-3s.mp4",
             "side-l-in": M5 + "sidebend-left-arm-in-3s.mp4", "side-l-out": M5 + "sidebend-left-arm-out-3s.mp4"})
M7 = M2 + "07-shoulder-x3-v2/"; PREP = "production/ep06/build/prep/"
if EP == "ep06":
    CLIP.update({"arms-front": PREP + "arms-front-4s.mp4", "arms-in": PREP + "arms-in.mp4", "arms-out": PREP + "arms-out.mp4",
                 "arms-side": M2 + "10-breath-arms-v2-2/arms-side-6s-1080p.mp4",
                 "sh-setup": M7 + "setup-normal-8s-1080p.mp4", "sh-setup-b": PREP + "sh-setup-to-back.mp4",
                 "sh-return-f": PREP + "sh-front-to-return.mp4", "sh-return": M7 + "return-normal-5s-1080p.mp4",
                 # 肩回しは1周5秒。前4周 = 入り＋定常3周、後ろ4周 = 定常3周＋抜け（rep ごとに別クリップ）
                 "sh-front": [M7 + "normal-in-5s-1080p.mp4", PREP + "sh-front-a.mp4", PREP + "sh-front-b.mp4", PREP + "sh-front-a.mp4"],
                 "sh-back": [PREP + "sh-back-a.mp4", PREP + "sh-back-b.mp4", PREP + "sh-back-a.mp4", M7 + "normal-out-5s-1080p.mp4"]})
if EP == "ep07":
    PREP = "production/ep07/build/prep/"; B7 = "reports/ep07-ball/"
    CLIP.update({"ball": B7 + "ball-press-6s.mp4", "grip-slow": PREP + "grip-8s.mp4",
                 # ボールの出入りと肘は PC 書き出し待ち（production/ep07/pc-render-request.md）。無い間は prep07 の仮（溶かし）
                 # PC 書き出し（2caa8d4）は待機との境目を prep07 で短く溶かした版（*-pc.mp4）を使う。無ければ仮の溶かし
                 "ball-in": PREP + "ball-in-pc.mp4" if os.path.exists(P(B7, "ball-in-3s.mp4")) else PREP + "ball-in-tmp.mp4",
                 "ball-out": PREP + "ball-out-pc.mp4" if os.path.exists(P(B7, "ball-out-3s.mp4")) else PREP + "ball-out-tmp.mp4"})
    ELBOW = os.path.exists(P(B7, "elbow-6s.mp4"))
    if ELBOW: CLIP.update({"elbow": B7 + "elbow-6s.mp4", "elbow-in": PREP + "elbow-in-pc.mp4", "elbow-out": PREP + "elbow-out-pc.mp4"})
if EP == "ep10":
    CLIP["grip-slow"] = "production/ep07/build/prep/grip-8s.mp4"  # 第7本目のゆっくりグーパー（0.5倍、無ければ __main__ で作る）
# 手を上げたまま話す所: 動きクリップの頭 H 秒（ほぼ静止）を行き来する
HOLD = {"front": ("grip", 0.8), "ball": ("ball", 0.3), "elbow": ("elbow", 0.3), "armup-r": ("side-r", 0.3), "armup-l": ("side-l", 0.3)}
# 周期と、掛け声の各区切りの立ち上がりを置く位相（秒）
PHASE = {"breath": (10, [0.0, 5.0]), "breath-cool": (10, [0.0, 5.0]), "ankle": (5, [0.0, 2.5]), "heel": (6, [0.0, 3.0]),
         "knee-r": (6, [0.0, 3.0]), "knee-l": (6, [0.0, 3.0]), "stretch": (9, [0.0, 4.0, 5.0]), "shrug": (6, [0.0, 2.6]),
         "march": (4, [0.0, 1.0, 2.0, 3.0]), "grip": (4, [0.0, 2.0]), "wrist-r": (4, []), "wrist-l": (4, []),
         "pelvis": (6, [0.0, 3.0]), "twist-r": (10, [0.0, 3.0, 7.0]), "twist-l": (10, [0.0, 3.0, 7.0]),
         "side-r": (10, [0.0, 4.0, 6.0]), "side-l": (10, [0.0, 4.0, 6.0]),
         "arms-front": (4, [0.0, 2.0]), "arms-side": (6, [0.05, 3.0]),
         "ball": (6, [1.0, 3.0, 4.5]), "grip-slow": (8, [0.0, 4.0]), "elbow": (6, [0.0, 3.0]), "sh-front": (5, []), "sh-back": (5, [])}
PANEL = {"ankle": ("muscle-ankle-pump-front-v3.1.mp4", False), "heel": ("muscle-heel-raise-v3.6.mp4", False),
         "knee-r": ("muscle-knee-extension-v3.6.mp4", True), "knee-l": ("muscle-knee-extension-v3.6.mp4", False)}
LABEL_BOX = (22, 22, 510, 152)
# 第5本目〜の筋肉パネル（ノリ Blender、production/materials/muscle/、800x800・文字入り＝帯は付けない）
# 右向きの動き（-r）はそのまま、左（-l）は反転して左上の文字だけ元に戻す。骨盤は右上に横向き小窓があるので左上に出す
MUSCLE = {"pelvis": ("muscle-pelvic-tilt-v1.mp4", False), "twist-r": ("muscle-trunk-twist-v1.mp4", False),
          "twist-l": ("muscle-trunk-twist-v1.mp4", True), "side-r": ("muscle-side-bend-v1.mp4", False),
          "side-l": ("muscle-side-bend-v1.mp4", True), "shrug": ("muscle-shrug-v1.mp4", False), "stretch": ("muscle-arm-raise-v1.mp4", False),
          "arms-front": ("muscle-arm-raise-v1.mp4", False)}
MUSCLE_LABEL = (0, 0, 800, 182)
PANEL_POS = {"pelvis": (40, 40)}
# 第2本目の肩回しの窓（第1本目の窓素材＋矢印、反転・5秒/周に合わせ済み、20秒）。ep02 の build-video-ep02.py で再生成できる
WINDOW_PRE = {"sh-front": "production/ep02/build/windows/window-02-shoulder.mp4", "sh-back": "production/ep02/build/windows/window-03-shoulder.mp4"}
# 第9本目: 足元の見本 = 同じクリップ（1080p）の膝から下を 440角で切って拡大、左に出す（右上は筋肉パネル）
FOOTWIN = {"heel": (770, 650, 400), "ankle": (770, 650, 400), "march": (770, 650, 400)} if EP in ("ep09", "ep10") else {}
WINDOW = {"wrist-r": M4 + "wrist-right-4s-zoom-clean-2048.mp4", "wrist-l": M4 + "wrist-left-4s-zoom-clean-2048.mp4"}
DISPLAY = [("せつちゃん", "セッちゃん"), ("せつこ", "節子"), ("じゅっぷん", "10分"), ("さんかい", "三回"), ("よんかい", "四回"), ("にかい", "2回"),
           ("いちがつついたちの、あさしちじ", "1月1日の朝7時"),
           ("じっしゅもく", "十種目"), ("イエスウッド", "YESWOOD"), ("ワイ、ゼロゼロ、エス、じゅうに", "Y00S12"),
           ("よんじゅうごてんごセンチ", "45.5センチ"), ("ひゃっキロ", "100キロ"),
           ("ふしとも", "ふし友"), ("げつ・すい・きんのあさしちじ", "月・水・金の朝7時")]
CAUTION = {"s01-cautions-02": "痛いところはお休み。気分が悪ければすぐ休む",
           "s01-cautions-03": "治療中の方は、お医者さんに相談してから",
           "s01-cautions-05": "ぐらぐらしないイスで。お水を近くに"}
if EP == "ep03":
    CAUTION["s01-cautions-04"] = "膝が痛む日・腫れている日は、見るだけで"
elif EP == "ep05":
    # 痛い時の案内は「お休み」に統一（2026-12-15監査）。s01-cautions-04 は前半「今日は腰を動かします。」だけ使い、要約帯は出さない
    CAUTION["s01-cautions-05"] = "ぐらぐらしないイスで。お水を近くに"
elif EP == "ep07":
    CAUTION["s01-cautions-05"] = "ぐらぐらしないイスで。お水を近くに"
    CAUTION["s-add-09"] = "動くと痛む種目はお休み。痛みのない範囲で"
elif EP == "ep10":
    CAUTION["s01-cautions-05"] = "ぐらぐらしないイスで。お水を近くに"
    CAUTION["s-add-09"] = "動くと痛む種目はお休み。痛みのない範囲で"
    CAUTION["s01-chair-01"] = "脚が動かないイスで。キャスター付き・回るイスは避ける"
elif EP == "ep09":
    CAUTION["s01-cautions-05"] = "ぐらぐらしないイスで。お水を近くに"
    CAUTION["s-add-09"] = "動くと痛む種目はお休み。痛みのない範囲で"
    CAUTION["s01-cautions-04"] = "足が痛む日・しびれる日は、見るだけで"
elif EP == "ep06":
    CAUTION["s01-cautions-05"] = "ぐらぐらしないイスで。お水を近くに"
    CAUTION["s-add-09"] = "動くと痛む種目はお休み。痛みのない範囲で"
else:
    CAUTION.pop("s01-cautions-05"); CAUTION["s00-opening-03"] = "めまい・ふらつきがある日はお休み"

# ---------- 台本の並び（timetable-<ep>-v2.md） ----------
def S(*ids): return [("say", i) for i in ids]
def G(t): return [("gap", t)]
def R(m, n, cue=None, digits=True, panel=False, window=False, counts=False): return [("reps", m, n, cue, digits, panel, window, counts)]
def C(m): return [("clip", m)]
def T(k): return [("talk", k)]
if EP == "ep03":
    BLOCKS = [
        ("挨拶", None, S(*[f"s00-opening-0{i}" for i in range(1, 5)])),
        ("お約束", None, S(*[f"s01-cautions-0{i}" for i in range(1, 8)])),
        ("深呼吸", "深呼吸", S("s02-breath-01") + R("breath", 3, "s02-breath-cue", digits=False)),
        ("足首の上げ下げ", "足首の上げ下げ", S("s03-ankle1-01") + R("ankle", 10, "s03-ankle-cue", panel=True)),
        ("小話1", None, T(1)),
        ("膝伸ばし 右", "膝伸ばし（右）", S("s04-knee-r-01", "s04-knee-r-02") + C("knee-r-in") + R("knee-r", 5, "s04-knee-cue", panel=True) + C("knee-r-out")),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02") + G(2.0)),
        ("膝伸ばし 左", "膝伸ばし（左）", S("s06-knee-l-01") + C("knee-l-in") + R("knee-l", 5, "s04-knee-cue", panel=True) + C("knee-l-out") + S("s06-knee-l-02")),
        ("小話2", None, T(2)),
        ("足首 2", "足首の上げ下げ", S("s07-ankle2-01") + R("ankle", 8, "s03-ankle-cue", panel=True)),
        ("かかと上げ", "かかと上げ", S("s08-heel-01") + R("heel", 8, "s08-heel-cue", panel=True)),
        ("小話3", None, T(3)),
        ("足首 3", "足首の上げ下げ", S("s09-ankle3-01") + R("ankle", 6, "s03-ankle-cue", panel=True) + S("s09-ankle3-02")),
        ("クールダウン", "深呼吸", S("s10-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s10-cooldown-02")),
        ("締め", None, S(*[f"s11-closing-0{i}" for i in range(1, 8)]) + G(1.0)),
    ]
elif EP == "ep05":
    # 声のファイル名はノリの line_inventory.csv（3b2c269）に合わせる
    TW = ["s06-twist-r", "s06-twist-hold", "s06-twist-return"]; TWL = ["s06-twist-l", "s06-twist-hold", "s06-twist-return"]
    SD = ["s07-sidebend-cue", "s07-sidebend-hold", "s07-sidebend-return"]
    BLOCKS = [
        ("挨拶", None, S(*[f"s00-opening-0{i}" for i in range(1, 5)])),
        ("お約束", None, S(*[f"s01-cautions-0{i}" if i != 4 else "s01-cautions-04-short" for i in range(1, 8)])),
        ("深呼吸", "深呼吸", S("s02-breath-01") + R("breath", 3, "s02-breath-cue", digits=False)),
        ("肩すくめ", "肩の上げ下げ", S("s03-shrug-01", "s03-shrug-02") + R("shrug", 6, "s03-shrug-cue", panel=True)),
        ("小話1", None, T(1)),
        ("骨盤の前後", "骨盤の前後ゆらし", S("s04-pelvis-01", "s04-pelvis-02", "s04-pelvis-03", "s04-pelvis-04") + R("pelvis", 10, "s04-pelvis-cue", panel=True)),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02") + G(1.5)),
        ("体のひねり", "体のひねり", S("s06-twist-01", "s06-twist-02", "s06-twist-03") + R("twist-r", 1, TW, digits=False, panel=True) + R("twist-l", 1, TWL, digits=False, panel=True)
         + R("twist-r", 1, TW, digits=False, panel=True) + R("twist-l", 1, TWL, digits=False, panel=True) + R("twist-r", 1, TW, digits=False, panel=True) + R("twist-l", 1, TWL, digits=False, panel=True)),
        ("小話2", None, T(2)),
        ("体側伸ばし", "体の横のばし", [("pose", "armup-r"), ("clipsay", "side-r-in", "s07-sidebend-01", 0.3)] + S("s07-sidebend-02", "s07-sidebend-05") + R("side-r", 2, SD, panel=True)
         + [("pose", "idle")] + C("side-r-out") + [("pose", "armup-l"), ("clipsay", "side-l-in", "s07-sidebend-03", 0.3)] + R("side-l", 2, SD, panel=True)
         + [("pose", "idle"), ("clipsay", "side-l-out", "s07-sidebend-04", 0.3)]),
        ("背伸び", "背伸び", S("s08-stretch-01", "s08-stretch-02") + R("stretch", 3, "s08-stretch-cue", panel=True)),
        ("小話3", None, T(3)),
        ("クールダウン", "深呼吸", S("s09-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s09-cooldown-02")),
        ("締め", None, S(*[f"s10-closing-0{i}" for i in range(1, 8)]) + G(1.0)),
    ]
elif EP == "ep06":
    SD = ["s07-sidebend-cue", "s07-sidebend-hold", "s07-sidebend-return"]
    # 区間の秒（decision-final: 締め75→50、背伸び55→65、姿勢見直し20→35、計600）。足りない分は区間の終わりを待機でうめる
    BLOCKS = [
        ("挨拶", None, S("s00-opening-01", "s-add-01", "s00-opening-02", "s00-opening-03", "s00-opening-04")),
        ("お約束", None, S("s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s01-cautions-04-short", "s-add-09",
                         "s01-cautions-05", "s01-cautions-06", "s01-cautions-07")),
        ("深呼吸", "深呼吸", S("s02-breath-01") + R("breath", 3, "s02-breath-cue", digits=False)),
        ("肩すくめ", "肩の上げ下げ", S("s03-shrug-01") + R("shrug", 6, "s03-shrug-cue", panel=True) + S("s-add-04")),
        # 肩回し: 前4周 → いったん腕を下ろす（dot round2）→ 後ろ4周 → 下ろす。「大きな円」の後半は使わない
        ("肩回し", "肩回し", S("s04-shoulders-01-short", "s-add-03") + [("clipsay", "sh-setup", "s04-shoulders-02", 5.8)]
         + R("sh-front", 4, window=True, counts=True) + [("clipsay", "sh-return-f", "s04-shoulders-04", 0.6)]
         + S("s04-shoulders-03") + C("sh-setup-b") + R("sh-back", 4, window=True, counts=True)
         + [("clipsay", "sh-return", "s04-shoulders-04", 0.6)] + S("s-add-05")),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02") + G(1.5)),
        # 腕上げ: 2026-12-20 せいたろう決定「第1本目E＋溶かしではなく別素材で」→ 第2本目の腕上げ（横）PC描画 6秒（上げ3・下ろし3、太もも→太もも）×6。
        # 説明の声も第2本目（横から）に合わせる。ep06 の「前から」の2行は使わない
        ("腕を横から上げる", "腕を横から上げる", S("s06-arms-side-01") + R("arms-side", 6, "s06-arms-cue") + S("s-add-06")),
        ("体側伸ばし", "体の横のばし", [("pose", "armup-r"), ("clipsay", "side-r-in", "s07-sidebend-01", 0.3)] + S("s07-sidebend-02") + R("side-r", 2, SD, panel=True)
         + [("pose", "idle")] + C("side-r-out") + [("pose", "armup-l"), ("clipsay", "side-l-in", "s07-sidebend-03", 0.3)] + R("side-l", 2, SD, panel=True)
         + [("pose", "idle"), ("clipsay", "side-l-out", "s07-sidebend-04", 0.3)] + S("s-add-07")),
        ("背伸び", "背伸び", S("s08-stretch-01", "s-add-02") + R("stretch", 4, "s08-stretch-cue", panel=True) + S("s-add-08")),
        ("姿勢の見直し", "座り直し", S("s09-posture-01", "s09-posture-02-short", "s-add-10")),
        ("クールダウン", "深呼吸", S("s10-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s10-cooldown-02")),
        ("締め", None, S(*[f"s11-closing-0{i}" for i in range(1, 8)]) + G(1.0)),
    ]
    TARGET = [35, 60, 40, 45, 80, 25, 50, 70, 65, 35, 45, 50]
elif EP == "ep07":
    # production/ep07/script-ep07-final.md の600秒表。手を前に出したまま話す所は「前で待機」（grip-4s の頭）
    BALL = ["s07-ball-push", "s07-ball-hold", "s07-ball-release"]
    ELB = ((S("s07-elbows-01") + [("pose", "elbow")] + C("elbow-in") + R("elbow", 6, "s07-elbows-02") + [("pose", "idle")] + C("elbow-out") + S("s07-elbows-03"))
           if ELBOW else (S("s03-shrug-01") + R("shrug", 6, "s03-shrug-cue", panel=True)))  # 肘のPC素材が無い間は肩の上げ下げ（台本の差し替え案）
    BLOCKS = [
        ("挨拶", None, S("s00-opening-01", "s00-opening-02", "s00-opening-03", "s00-opening-04")),
        ("お約束", None, S("s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s-add-09", "s01-cautions-05", "s01-cautions-06", "s01-cautions-07")),
        ("深呼吸", "深呼吸", S("s02-breath-01") + R("breath", 3, "s02-breath-cue", digits=False)),
        ("グーパー", "グーパー", [("pose", "front"), ("clipsay", "wrist-in", "s03-grip-01", 0.3)] + R("grip", 8, "s04-hands-02") + S("s03-grip-loc")),
        ("手首回し", "手首回し", S("s04-wrist-01", "s04-hands-04") + R("wrist-r", 4, window=True, counts=True)
         + S("s04-hands-05") + R("wrist-l", 4, window=True, counts=True) + [("pose", "idle"), ("clipsay", "wrist-out", "s04-hands-06", 0.3)] + S("s04-wrist-loc")),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02") + G(1.5)),
        ("肘の曲げ伸ばし" if ELBOW else "肩の上げ下げ", "肘の曲げ伸ばし" if ELBOW else "肩の上げ下げ", ELB),
        ("ボール", "ボールはさみ押し", S("s07-ball-01", "s07-ball-02") + [("pose", "ball")] + C("ball-in") + R("ball", 6, BALL)
         + S("s07-ball-03") + R("ball", 6, BALL) + [("pose", "idle")] + C("ball-out") + S("s07-ball-loc")),
        ("グーパー2", "グーパー", S("s08-grip2-01") + [("pose", "front")] + C("wrist-in") + R("grip", 4, "s04-hands-02")
         + S("s08-grip2-02") + R("grip-slow", 3, "s08-grip2-slow-cue")),
        ("手首回し2", "手首回し", S("s09-wrist2-01", "s04-hands-04") + R("wrist-r", 4, window=True, counts=True)
         + S("s04-hands-05") + R("wrist-l", 4, window=True, counts=True) + [("pose", "idle"), ("clipsay", "wrist-out", "s04-hands-06", 0.3)]),
        ("クールダウン", "深呼吸", S("s10-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s10-cooldown-02")),
        ("締め", None, S(*[f"s11-closing-0{i}" for i in range(1, 8)]) + G(1.0)),
    ]
    TARGET = [35, 55, 40, 50, 60, 25, 55, 75, 50, 40, 45, 70]
elif EP == "ep09":
    # production/ep09/script-ep09-final.md の600秒表。回数は素材の周期どおりの実数（数の札も同じ）
    BLOCKS = [
        ("挨拶", None, S("s00-opening-01", "s00-opening-02", "s00-opening-03", "s00-opening-04")),
        ("お約束", None, S("s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s01-cautions-04", "s-add-09",
                         "s01-cautions-05", "s01-cautions-06", "s01-cautions-07")),
        ("深呼吸と足の裏", "深呼吸", S("s02-breath-01", "s02-breath-arms") + R("breath", 3, "s02-breath-cue", digits=False) + S("s02-sole-01", "s02-sole-02") + G(6.0)),
        ("かかと上げ", "かかと上げ", S("s08-heel-01") + R("heel", 4, "s08-heel-cue", panel=True, window=True) + S("s03-heel-loc", "s03-heel-02")
         + R("heel", 4, "s08-heel-cue", panel=True, window=True) + S("s03-heel-03") + R("heel", 4, "s08-heel-cue", panel=True, window=True)),
        ("つま先上げ", "つま先の上げ下げ", S("s03-ankle1-01") + R("ankle", 4, "s03-ankle-cue", panel=True, window=True) + S("s04-toe-loc", "s07-ankle2-01")
         + R("ankle", 4, "s03-ankle-cue", panel=True, window=True) + S("s04-toe-03") + R("ankle", 4, "s03-ankle-cue", panel=True, window=True)),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02", "s05-rest-03") + G(1.5)),
        ("足踏み", "足踏み", S("s07-march-01") + R("march", 5, "s07-march-cue", digits=False, window=True) + S("s05-rest-01", "s07-march-02")
         + R("march", 5, "s07-march-cue", digits=False, window=True) + S("s07-march-03", "s06-march-loc")),
        ("仕上げ", "かかと・つま先", S("s07-finish-01") + R("heel", 2, "s08-heel-cue", window=True) + R("ankle", 2, "s03-ankle-cue", window=True)
         + S("s09-ankle3-02", "s07-finish-02") + G(5.0)),
        ("クールダウン", "深呼吸", S("s10-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s10-cooldown-02")),
        ("締め", None, S("s09-closing-01", "s09-closing-02", "s11-closing-03", "s11-closing-04", "s11-closing-05", "s09-closing-06", "s09-closing-07") + G(1.0)),
    ]
    TARGET = [35, 55, 65, 95, 80, 30, 75, 55, 45, 65]
elif EP == "ep10":
    # production/ep10/script-ep10-final.md の600秒表。イスの紹介は体操と分けた区間（動きなし・PR表記、30秒以内）
    BLOCKS = [
        ("挨拶", None, S("s00-opening-01", "s00-opening-02", "s00-opening-03", "s00-opening-05", "s00-opening-04")),
        ("お約束", None, S("s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s-add-09", "s01-cautions-05", "s01-chair-01",
                         "s01-cautions-06", "s01-cautions-07")),
        ("深呼吸", "深呼吸", S("s02-breath-01", "s02-breath-arms") + R("breath", 3, "s02-breath-cue", digits=False) + S("s02-breath-02")),
        ("肩すくめ", "肩すくめ", S("s03-shrug-01") + R("shrug", 6, "s03-shrug-cue", panel=True) + S("s-add-04", "s03-shrug-02")
         + R("shrug", 6, "s03-shrug-cue", panel=True)),
        ("グーパー", "グーパー", [("pose", "front"), ("clipsay", "wrist-in", "s04-grip-01", 0.3)] + R("grip", 8, "s04-hands-02")
         + S("s08-grip2-02") + R("grip-slow", 3, "s08-grip2-slow-cue") + [("pose", "idle"), ("clipsay", "wrist-out", "s04-hands-06", 0.3)] + S("s03-grip-loc")),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02") + G(1.5)),
        ("かかと上げ・足踏み", "かかと上げ・足踏み", S("s08-heel-01") + R("heel", 4, "s08-heel-cue", panel=True, window=True)
         + S("s06-heel-02") + R("heel", 4, "s08-heel-cue", panel=True, window=True)
         + S("s07-march-01") + R("march", 5, "s07-march-cue", digits=False, window=True) + S("s07-march-02")
         + R("march", 5, "s07-march-cue", digits=False, window=True) + S("s07-march-03")),
        ("ひと休み2", None, S("s07-back-01") + G(6.0)),
        ("イスの紹介", None, S("s07-chair-01", "s07-chair-02", "s07-chair-03")),
        ("クールダウン", "深呼吸", S("s10-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s10-cooldown-02")),
        ("締め", None, S("s09-closing-01", "s09-closing-02", "s11-closing-03", "s11-closing-04", "s11-closing-05", "s11-closing-06", "s09-closing-07") + G(1.0)),
    ]
    TARGET = [40, 60, 45, 90, 79, 16, 110, 22, 32, 47, 59]
else:
    BLOCKS = [
        ("挨拶", None, S(*[f"s00-opening-0{i}" for i in range(1, 5)])),
        ("お約束", None, S(*[f"s01-cautions-0{i}" for i in range(1, 6)])),
        ("深呼吸", "深呼吸", S("s02-breath-01") + R("breath", 3, "s02-breath-cue", digits=False)),
        ("足首の曲げ伸ばし", "足首の曲げ伸ばし", S("s03-ankle-01") + R("ankle", 10, "s03-ankle-cue", panel=True)),
        ("小話1", None, T(1)),
        # 手を前に出した姿勢のまま話す所は「前で待機」（grip-4s の頭0.8秒＝静止部分を行き来）。出す・戻すの動きに声を重ねる
        ("グーパー・手首回し", "グーパー・手首回し", [("clipsay", "wrist-in", "s04-hands-01", 0.8), ("pose", "front")]
         + R("grip", 2, "s04-hands-02", digits=False)
         + S("s04-hands-03", "s04-hands-04") + R("wrist-r", 4, window=True, counts=True)
         + S("s04-hands-05") + R("wrist-l", 4, window=True, counts=True) + [("pose", "idle"), ("clipsay", "wrist-out", "s04-hands-06", 0.3)]),
        ("ひと休み", None, S("s05-rest-01", "s05-rest-02") + G(1.5)),
        ("背伸び", "背伸び", S("s06-stretch-01", "s06-stretch-02") + R("stretch", 4, "s06-stretch-cue")
         + S("s06-stretch-rest") + G(3.0) + S("s06-stretch-03") + R("stretch", 3, "s06-stretch-cue")),
        ("小話2", None, T(2)),
        ("足踏み", "足踏み", S("s07-march-01") + R("march", 8, "s07-march-cue", digits=False) + S("s07-march-02")
         + R("march", 5, "s07-march-cue", digits=False) + S("s07-march-03")),
        ("小話3", None, T(3)),
        ("肩の上げ下げ", "肩の上げ下げ", S("s08-shrug-01") + R("shrug", 9, "s08-shrug-cue")),
        ("クールダウン", "深呼吸", S("s09-cooldown-01") + R("breath-cool", 3, "s02-breath-cue", digits=False) + S("s09-cooldown-02")),
        ("締め", None, S(*[f"s10-closing-0{i}" for i in range(1, 8)]) + G(1.0)),
    ]
LINE_GAP, BLOCK_GAP = 0.5, 2.0
# 台本と声が違う行（声に合わせる）: 第3本目の笑いの一言は TTS が1文目だけ（01e6901）
TELOP_LEFT = {"体の横のばし", "背伸び"} if EP == "ep06" else ({"体の横のばし"} if EP == "ep05" else set())
TITLE = {"ep06": ("背中と姿勢の10分", 0.0, 10.0), "ep07": ("手と指の10分", 0.0, 10.0), "ep09": ("足の裏の10分", 0.0, 10.0),
         "ep10": ("総まとめの10分", 0.0, 10.0)}.get(EP)  # 冒頭10秒の題名（Gemini round2）
OVERRIDE = {"s05-rest-02": "私も、買い物袋を持って歩くと、膝が笑います。"} if EP == "ep03" else {}

# ---------- 声 ----------
PH_DIR = os.path.join(BUILD, "placeholder"); PH = set()
def vpath(fid, text=None):
    """声ファイル。無ければ（第5本目の v0）文字数から見積もった長さの無音を置く"""
    f = os.path.join(VOICE, fid + ".wav")
    if EP == "ep07":
        if os.path.exists(f): return f
        return P(VOICE07[fid])
    if EP == "ep10" and fid in TIGHT10 and os.path.exists(f):  # イス紹介は30秒以内: 頭尾と文中の長い無音を詰めた版
        return tight10(fid, f)
    if EP in ("ep09", "ep10") and not os.path.exists(f) and fid in VOICEX:
        return P(VOICEX[fid])
    if EP == "ep06" and fid in VOICE06:
        g = P(VOICE06[fid]) if not VOICE06[fid].startswith("prep:") else P(PREP, VOICE06[fid][5:] + ".wav")
        return g
    if os.path.exists(f) or EP not in ("ep05", "ep06", "ep09", "ep10"): return f
    os.makedirs(PH_DIR, exist_ok=True); g = os.path.join(PH_DIR, fid + ".wav"); PH.add(fid)
    if not os.path.exists(g):
        tx = text or TEXTS[fid]; d = len(tx.replace("ー", "")) * 0.165 + 0.3 + 0.35 * tx.count("ー")
        with wave.open(g, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"\0\0" * int(d * SR))
    return g
TEXTS = {}
# 第10本目: イスの紹介3行（実声で合計約32秒）を30秒以内に収める。声そのものは変えず、頭0.05・尾0.1秒を残して無音を切り、
# 文中の0.35秒を超える無音を0.35秒に詰める（-40dB 未満を無音とみなす、10ms 単位）
TIGHT10 = {"s07-chair-01", "s07-chair-02", "s07-chair-03"}
def tight10(fid, f):
    out = os.path.join(BUILD, "prep", fid + "-tight.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(f): return out
    x, sr = wav(f); h = sr // 100; n = len(x) // h
    db = 20 * np.log10(np.array([np.sqrt(np.mean(x[i * h:(i + 1) * h] ** 2)) + 1e-9 for i in range(n)]))
    on = np.where(db > -40)[0]; a, b = max(0, on[0] - 5), min(n, on[-1] + 11); keep, run = [], []
    for i in range(a, b):
        if db[i] > -40:
            keep += run[:18] + run[-17:] if len(run) > 35 else run; run = []; keep.append(i)
        else: run.append(i)
    keep += run[:10]
    y = np.concatenate([x[i * h:(i + 1) * h] for i in keep]); fd = int(0.005 * sr); y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    return out
# 第7本目: production/ep07/voice/ に無い行は既存の声（voice-request.md の「既存を使う行」）
_E6 = "production/ep06/voice/"
VOICE07 = {**{k: _E6 + k + ".wav" for k in ["s00-opening-01", "s00-opening-04", "s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s01-cautions-05",
                                              "s01-cautions-06", "s01-cautions-07", "s02-breath-01", "s02-breath-cue", "s05-rest-01", "s10-cooldown-01",
                                              "s10-cooldown-02", "s11-closing-03", "s11-closing-04", "s11-closing-05", "s03-shrug-01", "s03-shrug-cue"]},
           "s-add-09": "production/ep06/voice-added/add09-anzen.wav",
           **{f"s04-hands-0{i}": f"production/ep04/voice/s04-hands-0{i}.wav" for i in (2, 4, 5, 6)},
           **{f"s07-elbows-0{i}": f"production/ep01-v2/materials/voice-lines/s07-elbows-0{i}.wav" for i in (1, 2, 3)}}
TEXT07 = {"s04-hands-02": "開いて、握って。開いて、握って。", "s04-hands-04": "右回りに四回。", "s04-hands-05": "左回りに四回。", "s04-hands-06": "手を太ももに戻します。",
          "s07-elbows-01": "肘を曲げて、手を肩に近づけます。次に、前にすっと伸ばします。", "s07-elbows-02": "曲げてー、伸ばしてー。", "s07-elbows-03": "指先まで、気持ちよく伸ばしましょう。",
          "s07-ball-push": "押してー。", "s07-ball-hold": "そのまま。", "s07-ball-release": "放してー。"}
# 第9本目: production/ep09/voice/ に無い行は既存の声（voice-request.md の「既存を使う行」）
_E3, _E4 = "production/ep03/voice/", "production/ep04/voice/"
VOICE09 = {**{k: _E3 + k + ".wav" for k in ["s00-opening-01", "s00-opening-04", "s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s01-cautions-05",
                                              "s01-cautions-06", "s01-cautions-07", "s02-breath-01", "s02-breath-cue", "s08-heel-01", "s08-heel-cue",
                                              "s03-ankle1-01", "s03-ankle-cue", "s07-ankle2-01", "s09-ankle3-02", "s10-cooldown-01", "s10-cooldown-02",
                                              "s11-closing-03", "s11-closing-04", "s11-closing-05"]},
           **{k: _E4 + k + ".wav" for k in ["s07-march-01", "s07-march-02", "s07-march-03", "s07-march-cue", "s05-rest-01"]},
           "s-add-09": "production/ep06/voice-added/add09-anzen.wav"}
TEXT09 = {"s08-heel-01": "次は、両足のかかとを、ゆっくり上げます。イスの座面を持っても大丈夫です。", "s08-heel-cue": "上げてー、下ろしてー。",
          "s03-ankle1-01": "ここからは足です。かかとを床につけたまま、つま先を上げ下げします。", "s03-ankle-cue": "上げてー、下げてー。",
          "s07-ankle2-01": "もう一度、足首です。さっきより小さくても大丈夫です。", "s09-ankle3-02": "足の裏を床にぺったりつけて、足の位置を確かめましょう。",
          "s07-march-01": "座ったまま、足踏みをします。足を少し上げて、右、左。", "s07-march-cue": "右、左、右、左。",
          "s07-march-02": "もう一度、足踏み。", "s07-march-03": "はい、足を止めます。", "s05-rest-01": "ひと休みしましょう。"}
# 第10本目: production/ep10/voice/ に無い行は既存の声（voice-request.md の「既存を使う行」）
VOICE10 = {**{k: _E3 + k + ".wav" for k in ["s00-opening-01", "s00-opening-04", "s01-cautions-01", "s01-cautions-02", "s01-cautions-03", "s01-cautions-05",
                                              "s01-cautions-06", "s01-cautions-07", "s02-breath-01", "s02-breath-cue", "s08-heel-01", "s08-heel-cue",
                                              "s10-cooldown-01", "s10-cooldown-02", "s11-closing-03", "s11-closing-04", "s11-closing-05"]},
           **{k: _E4 + k + ".wav" for k in ["s07-march-01", "s07-march-02", "s07-march-03", "s07-march-cue", "s05-rest-01", "s04-hands-02", "s04-hands-06"]},
           **{k: "production/ep06/voice/" + k + ".wav" for k in ["s03-shrug-01", "s03-shrug-cue"]},
           **{k: "production/ep07/voice/" + k + ".wav" for k in ["s08-grip2-02", "s08-grip2-slow-cue", "s03-grip-loc", "s11-closing-06"]},
           "s-add-09": "production/ep06/voice-added/add09-anzen.wav", "s-add-04": "production/ep06/voice-added/add04-katashibume.wav"}
TEXT10 = {k: TEXT09[k] for k in ["s08-heel-01", "s08-heel-cue", "s07-march-01", "s07-march-cue", "s07-march-02", "s07-march-03", "s05-rest-01"]}
TEXT10.update({k: TEXT07[k] for k in ["s04-hands-02", "s04-hands-06"]})
TEXT10.update({"s03-shrug-cue": "上げてー、下ろしてー。", "s08-grip2-slow-cue": "ひらいてー、にぎってー。",
               "s08-grip2-02": "最後は、ゆっくり。指一本一本まで、大きく開いて、ゆっくり握ります。",
               "s03-grip-loc": "指のつけ根から指先に、少し意識を向けてみましょう。", "s11-closing-06": "次回も、月・水・金の朝7時、いつもの時間に会いましょう。"})
VOICEX = VOICE10 if EP == "ep10" else VOICE09
# 第6本目: 声の差し替え（第5本目の録り直し版を使う行）と、前半だけ使う行（prep で切り出す: 元ファイル, 終わり秒）
VOICE06 = {"s06-arms-side-01": "production/ep02/voice/s06-arms-01.wav",  # 第2本目の腕上げ（横）の説明
           "s07-sidebend-01": "production/ep05/voice/s07-sidebend-01.wav",  # 「左手は、イスの横に下ろします」版（体側素材の手と一致）
           "s08-stretch-01": "production/ep05/voice/s08-stretch-01.wav",    # 「両手を上に」版（背伸び素材は手を組まない）
           "s01-cautions-04-short": "prep:s01-cautions-04-short", "s04-shoulders-01-short": "prep:s04-shoulders-01-short",
           "s09-posture-02-short": "prep:s09-posture-02-short"}
CUT06 = {"s01-cautions-04-short": ("s01-cautions-04", 1.95), "s04-shoulders-01-short": ("s04-shoulders-01", 2.12),
         "s09-posture-02-short": ("s09-posture-02", 5.70)}
EXTRA06 = {  # 追加声9行（decision-final、dot版で確定 2026-12-19 18:52）。ファイル名は仮（s-add-NN.wav が voice/ に届けばそのまま本番）
    "s-add-01": "短い動画から見てくださった方も、ありがとうございます。",
    "s-add-02": "腰を反らしすぎないよう、お尻はイスにしっかり乗せたままいきましょう。",
    "s-add-03": "息を吐きながら、小さな円で大丈夫ですよ。",
    "s-add-04": "肩のまわりの動きに、少し意識を向けてみましょう。",
    "s-add-05": "背中のあたりが動くのを感じられたら、それで大丈夫です。",
    "s-add-06": "腕や背中の上のほうに、少し意識を向けてみましょう。",
    "s-add-07": "脇から体の横にかけて、伸びる感じがあれば十分です。",
    "s-add-08": "背中が伸びる感じがあれば、そこで十分です。",
    "s-add-09": "動くと痛む種目はお休み。痛みのない範囲で、小さな動きから。",
    "s-add-10": "今の座り心地を、確かめてみましょう。"}  # 10行目（2026-12-20 せいたろう「する」）
# 追加声はノリ納品（71832c5、production/ep06/voice-added/、irodori 予備声）。届いていれば使い、無ければ仮の無音
ADD06 = ["welcome", "senobi-mae", "katamawashi-mae", "katashibume", "katamawashi", "udeage", "taisoku", "senobi", "anzen", "suwarinaoshi"]
for _i, _n in enumerate(ADD06, 1):
    _f = f"production/ep06/voice-added/add{_i:02d}-{_n}.wav"
    if os.path.exists(P(_f)): VOICE06[f"s-add-{_i:02d}"] = _f

def wav(path):
    with wave.open(path) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
        if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1)
    return x, sr

def dur(path):
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

# 語間に無音が無く自動判定が外れる掛け声の分割点上書き（秒）。s03-ankle-cue「上げてー、下げてー。」は
# 語境界0.83〜0.84秒の浅い谷しか無く、自動判定が語中の1.085秒を選んで「下げ」が切れた（2026-12-15監査）。
# s07-march-cue「右、左、右、左」も自動判定が語中（0.425/0.665/1.345）で切って「み／ぎひ／だり」と割れた（2026-12-15監査）。
# 包絡の谷: 右0.25〜0.59／左0.60〜1.01／右1.02〜1.29／左1.30〜1.75
SPLIT_OVERRIDE = {"s03-ankle-cue": [0.835], "s07-march-cue": [0.60, 1.02, 1.30]}

def split_points(path, n):
    if os.path.dirname(path) == PH_DIR:  # 仮の無音: 等分、立ち上がりは各区切りの頭
        d = dur(path); return [(round(d * i / n, 3), round(d * (i + 1) / n, 3), 0.0) for i in range(n)]
    """n 個に区切る。-35dB 以下が 0.06 秒以上続く無音のうち長い順に n-1 個の中点で切る -> [(a, b, onset_in_part)]"""
    x, sr = wav(path); thr = 10 ** (-35 / 20); hop = int(0.01 * sr)
    env = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x), hop)]); loud = env > thr
    first, last = np.argmax(loud), len(loud) - np.argmax(loud[::-1])
    gaps, k = [], first
    while k < last:
        if not loud[k]:
            j = k
            while j < last and not loud[j]: j += 1
            if j - k >= 6: gaps.append((j - k, k, j))
            k = j
        else: k += 1
    if len(gaps) < n - 1:  # はっきりした無音が無いときは、音量の谷（10ms・前後50msで平滑）の深い順
        sm = np.convolve(env, np.ones(11) / 11, mode="same"); cand = []
        for k in range(first + 15, last - 15):
            if sm[k] == sm[k - 10:k + 11].min(): cand.append((-sm[k], k, k + 1))
        gaps = [(g[0], g[1], g[2]) for g in sorted(cand, reverse=True)]
        sel = []
        for g in gaps:
            if all(abs(g[1] - h[1]) > 20 for h in sel): sel.append(g)
        gaps = sel
    gaps = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    assert len(gaps) == n - 1, (path, n, gaps)
    cuts = [0.0] + [(g[1] + g[2]) / 2 * 0.01 for g in gaps] + [len(x) / sr]
    ov = SPLIT_OVERRIDE.get(os.path.splitext(os.path.basename(path))[0])
    if ov and len(ov) == n - 1: cuts = [0.0] + ov + [len(x) / sr]
    out = []
    for a, b in zip(cuts, cuts[1:]):
        i = int(a * 100); on = i + np.argmax(loud[i:int(b * 100)])
        out.append((round(a, 3), round(b, 3), round(on * 0.01 - a, 3)))
    return out

def onset(path):
    x, sr = wav(path); hop = int(0.01 * sr)
    env = np.array([np.abs(x[i:i + hop]).max() for i in range(0, len(x), hop)])
    return np.argmax(env > 10 ** (-35 / 20)) * 0.01

EXTRA05 = {  # 第5本目: 声がまだ無い追加行（筋肉パネルの一言、2026-12-13）
    "s03-shrug-02": "肩の上に、力が入っているのを感じてください。", "s04-pelvis-04": "おなかと腰の後ろを、交互に使っています。",
    "s06-twist-03": "わき腹に、力が入っています。", "s07-sidebend-05": "傾けた反対側の、体の横が伸びています。",
    "s08-stretch-02": "脇の下から、体の横が伸びています。"}

def disp(t):
    for a, b in DISPLAY: t = t.replace(a, b)
    return t

def texts():
    if EP in ("ep09", "ep10"):
        import re
        out = {r["file"]: disp(r["text"]) for r in csv.DictReader(open(P("production/ep06/voice/line_inventory.csv")))}
        for line in open(P(f"production/{EP}/voice-request.md")):
            m = re.match(r"\| (s[\w-]+)\.wav \| (.+?) \|", line)
            if m: out[m.group(1)] = disp(m.group(2))
        out["s-add-09"] = EXTRA06["s-add-09"]; out["s-add-04"] = EXTRA06["s-add-04"]; out.update(TEXT09 if EP == "ep09" else TEXT10)
        TEXTS.update(out); return out
    if EP == "ep07":
        import re
        out = {r["file"]: disp(r["text"]) for r in csv.DictReader(open(P("production/ep06/voice/line_inventory.csv")))}
        for line in open(P("production/ep07/voice-request.md")):
            m = re.match(r"\| (s[\w-]+)\.wav \| (.+?) \|", line)
            if m: out[m.group(1)] = disp(m.group(2))
        out["s-add-09"] = EXTRA06["s-add-09"]; out.update(TEXT07)
        out["s08-grip2-slow-cue"] = "ひらいてー、にぎってー。"
        TEXTS.update(out); return out
    if EP == "ep06":
        out = {r["file"]: disp(r["text"]) for r in csv.DictReader(open(os.path.join(VOICE, "line_inventory.csv")))}
        out.update(EXTRA06)
        out["s01-cautions-04-short"] = "今日は背中を動かします。"
        out["s04-shoulders-01-short"] = "次は、肩を回します。"
        out["s09-posture-02-short"] = "お尻をイスの奥まで入れて、頭のてっぺんを、上から糸で引っぱられるように。"
        out["s07-sidebend-01"] = "次は、体の横を伸ばします。右手を上に上げて、左手は、イスの横に下ろします。"
        out["s08-stretch-01"] = "最後に、背伸びです。両手を上に、ゆっくり伸ばします。"
        out["s06-arms-side-01"] = "腕を、体の横からゆっくり上げます。肩の高さまでで大丈夫です。痛い方は、上がるところまでにしましょう。"
        TEXTS.update(out); return out
    if EP == "ep05":  # 声の読み文（line_inventory.csv）を表記に戻して使う。声が無い行は EXTRA05
        out = {r["file"]: disp(r["text"]) for r in csv.DictReader(open(os.path.join(VOICE, "line_inventory.csv")))}
        out.update(EXTRA05)
        out["s01-cautions-04-short"] = "今日は腰を動かします。"  # s01-cautions-04 の前半1.9秒（後半「腰が痛む日は小さく」は外した）
        out["s07-sidebend-01"] = "次は、体の横を伸ばします。右手を上に上げて、左手は、イスの横に下ろします。"  # 録り直し（4365fc7）。inventory の文は旧版のまま
        TEXTS.update(out); return out
    """表示文言: 確定台本（script-<ep>-final.md の本文）の「」行を順に、BLOCKS の声ファイルの初出順に対応させる"""
    import re
    md = open(P(f"reviews/work-orders/week-20261214/script-{EP}-final.md")).read().split("\n---\n")[1]
    quotes = []
    pat = r"「(.+?)」(?=\s*(?:（|※|$|「))" if EP == "ep05" else r"「(.+?)」(?=\s*(?:（|※|$))"
    for q in re.findall(pat, md, flags=re.M):
        if q not in quotes and q != "いち、に、さん、し。": quotes.append(q)  # カウントは count-master
    ids = []
    for _, _, items in BLOCKS:
        for it in items:
            fid = it[1] if it[0] == "say" else (it[3] if it[0] == "reps" else (it[2] if it[0] == "clipsay" else None))
            for f in (fid if isinstance(fid, list) else [fid]):
                if f and f not in ids: ids.append(f)
    assert len(ids) == len(quotes), (len(ids), len(quotes), list(zip(ids, quotes))[-5:])
    out = dict(zip(ids, quotes))
    out.update(OVERRIDE); TEXTS.update(out)
    return out

def talks():
    """small-talk-ep03-ep04.md の表 -> {N: [(file_id, text)]}"""
    if EP == "ep05":
        md = open(P("reviews/work-orders/week-20261214/small-talk-ep05.md")).read(); sec = md.split("## 第5本目")[1]
    else:
        md = open(P("reviews/work-orders/week-20261214/small-talk-ep03-ep04.md")).read()
        sec = md.split("## 第3本目" if EP == "ep03" else "## 第4本目")[1].split("\n## ")[0]
    out = {}
    for line in sec.splitlines():
        if line.startswith("| s-talk"):
            fid, tx = [c.strip() for c in line.strip("|").split("|")]
            out.setdefault(int(fid[6]), []).append((fid, tx))
    return out

# ---------- 計画 ----------
PAD = {}  # 第6本目: 区間ごとの足し秒（plan06 が決める）。{bi: (行間に足す秒, 区間の終わりに足す秒)}
SPREAD = {"挨拶", "お約束", "ひと休み", "締め"}  # 話だけの区間は、足し秒を行間に散らす（無言の待ちを作らない）

def plan06():
    """1回目は足し秒なしで各区間の素の長さを測り、TARGET との差を全体600秒に合う割合で足す"""
    PAD.clear(); pl = plan(); nat = [b["dur"] for b in pl["blocks"]]
    gaps = BLOCK_GAP * (len(BLOCKS) - 1); deficit = [max(0.0, T - (BLOCK_GAP if i < len(BLOCKS) - 1 else 0) - n) for i, (T, n) in enumerate(zip(TARGET, nat))]
    room = 600.0 - sum(nat) - gaps; k = min(1.0, room / sum(deficit)) if sum(deficit) > 0 else 0
    for i, (name, _, items) in enumerate(BLOCKS):
        add = deficit[i] * k; nsay = sum(1 for it in items if it[0] == "say")
        if name in SPREAD and nsay > 1:
            per = min(2.0, add / (nsay - 1)); PAD[i] = (per, add - per * (nsay - 1))
        else:
            PAD[i] = (0.0, add)
    return plan()

def plan():
    TX = texts(); TK = talks()
    t = 0.0; audio, subs, video, digits, telops, panels, windows, notes, blocks = [], [], [], [], [], [], [], [], []
    pose = ["idle"]
    def vid(kind, d, src=None):
        nonlocal t
        H = None
        if kind == "idle" and pose[0] in HOLD:
            m_, H = HOLD[pose[0]]; kind, src = "hold", CLIP[m_]
        if video and video[-1]["kind"] == kind and kind in ("idle", "hold") and video[-1]["src"] == (src or IDLE):
            video[-1]["dur"] = round(video[-1]["dur"] + d, 4)
        else:
            video.append({"kind": kind, "src": src or IDLE, "start": round(t, 4), "dur": round(d, 4), **({"hold": H} if H else {})})
        t += d
    def say(fid, text=None, at=None):
        f = vpath(fid); d = dur(f); s = t if at is None else at
        audio.append({"file": os.path.relpath(f, REPO), "a": 0.0, "b": None, "start": round(s, 4), "label": fid})
        subs.append({"label": fid, "text": text or TX[fid], "start": round(s, 4), "end": round(s + d, 4)})
        return d
    for bi, (name, tel, items) in enumerate(BLOCKS):
        b0 = t; lp, ep_ = PAD.get(bi, (0.0, 0.0)); ns = sum(1 for it in items if it[0] == "say"); k_ = 0
        for it in items:
            if it[0] == "say":
                d = say(it[1]); k_ += 1; vid("idle", d + LINE_GAP + (lp if k_ < ns else 0.0))
            elif it[0] == "gap":
                vid("idle", it[1])
            elif it[0] == "textonly":  # 声なしの字幕だけ（追加声が無い行）
                subs.append({"label": "textonly", "text": it[1], "start": round(t, 4), "end": round(t + it[2], 4)}); vid("idle", it[2] + LINE_GAP)
            elif it[0] == "pose":
                pose[0] = it[1]
            elif it[0] == "clipsay":
                _, m, fid, off = it; src = CLIP[m]
                cd = float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", P(src)]))
                d = say(fid, at=t + off); vid("clip", cd, src)
                if off + d + LINE_GAP > cd: vid("idle", off + d + LINE_GAP - cd)
            elif it[0] == "clip":
                src = CLIP[it[1]]; vid("clip", float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", P(src)])), src)
            elif it[0] == "talk":
                lines = TK[it[1]]; have = all(os.path.exists(os.path.join(VOICE, f + ".wav")) for f, _ in lines)
                if have:
                    for f, tx in lines:
                        d = say(f, tx); vid("idle", d + LINE_GAP)
                else:
                    est = sum(len(tx) * 0.165 + 0.5 for _, tx in lines)
                    notes.append({"text": f"小話{it[1]}（音声待ち・仮の無音 {est:.0f}秒）", "start": round(t, 3), "end": round(t + est, 3)})
                    vid("idle", est)
                vid("idle", 1.5)
            elif it[0] == "reps":
                _, m, n, cue, dg, pn, wn, cn = it
                per, ph = PHASE[m]; r0 = t
                if isinstance(cue, list):  # 段ごとに別ファイル（第5本目のひねり・体側伸ばし）
                    parts = [(0.0, None, onset(vpath(f)), f) for f in cue]
                else:
                    parts = [p + (cue,) for p in split_points(vpath(cue), len(ph))] if cue else []
                if m == "grip":   # 「開いて、握って。開いて、握って。」= 2回分を4つに割る
                    parts = [p + (cue,) for p in split_points(vpath(cue), 4)]
                for r in range(n):
                    c0 = t
                    vid("clip", per, CLIP[m][r] if isinstance(CLIP[m], list) else CLIP[m])
                    if m == "grip":
                        for (a, b, on, cf), off in zip(parts[(2 * r) % 4:(2 * r) % 4 + 2], ph):
                            audio.append({"file": os.path.relpath(vpath(cf), REPO), "a": a, "b": b, "start": round(c0 + off - on, 4), "label": cf})
                            subs.append({"label": cue, "text": None, "start": round(c0 + off, 4), "end": round(c0 + off + per / 2 - 0.1, 4), "part": [a, b]})
                    else:
                        for (a, b, on, cf), off in zip(parts, ph):
                            audio.append({"file": os.path.relpath(vpath(cf), REPO), "a": a, "b": b, "start": round(c0 + off - on, 4), "label": cf})
                            nxt = ph[ph.index(off) + 1] if ph.index(off) + 1 < len(ph) else per
                            if isinstance(cue, list):
                                subs.append({"label": cf, "text": TX[cf], "start": round(c0 + off, 4), "end": round(c0 + nxt - 0.1, 4)})
                            else:
                                subs.append({"label": cf, "text": None, "start": round(c0 + off, 4), "end": round(c0 + nxt - 0.1, 4), "part": [a, b]})
                    if cn:
                        k = r % 4 + 1; f = os.path.join(BUILD, "count-beats", f"count-{k:02d}.wav")
                        audio.append({"file": os.path.relpath(f, REPO), "a": 0.0, "b": None, "start": round(c0, 4), "label": f"count-{k}", "gain": 4.0})
                    if dg:
                        digits.append({"text": str(r + 1), "start": round(c0, 3), "end": round(c0 + per - 0.1, 3)})
                if pn:
                    panels.append({"m": m, "onsets": [round(r0 + per * r, 3) for r in range(n)], "period": per})
                if wn:
                    # 見本の小窓は全回出し続ける（1回目だけで消えていた、2026-12-15監査 03:16.92/03:35.50）
                    windows.append({"m": m, "start": round(r0, 3), "end": round(r0 + per * n, 3)})
        if ep_ > 0.01: vid("idle", ep_)
        if tel:
            telops.append({"text": tel, "start": round(b0, 3), "end": round(t, 3)})
        blocks.append({"name": name, "start": round(b0, 2), "dur": round(t - b0, 2)})
        if bi < len(BLOCKS) - 1: vid("idle", BLOCK_GAP)
    # 掛け声の字幕の文言: 区切りごとの文字（読点で割る）
    for s in subs:
        if s["text"] is None:
            full = TX[s["label"]]; pcs = [p for p in full.replace("。", "、").split("、") if p]
            a, b = s.pop("part"); ps = split_points(vpath(s["label"]), len(pcs))
            k = min(range(len(ps)), key=lambda i: abs(ps[i][0] - a))
            s["text"] = pcs[k] + ("。" if k == len(pcs) - 1 else "、")
    arrows = []
    if TITLE: telops.insert(0, {"text": TITLE[0], "start": TITLE[1], "end": TITLE[2]})
    if EP == "ep07" and not ELBOW: notes.append({"text": "v0: 肘はPC素材待ち（仮に肩の上げ下げ）", "start": 0.0, "end": round(t, 3)})
    if EP in ("ep09", "ep10") and PH: notes.append({"text": f"v0: 声は仮の無音（{len(PH)}行が音声待ち）", "start": 0.0, "end": round(t, 3)})
    if EP == "ep06" and PH: notes.append({"text": f"v0: 声は仮の無音（{len(PH)}行が音声待ち）", "start": 0.0, "end": round(t, 3)})
    if EP == "ep05":
        for v in video:
            if v["src"] == CLIP["pelvis"]: arrows.append(v["start"])
        if PH: notes.append({"text": f"v0: 声は仮の無音（{len(PH)}行が音声待ち）", "start": 0.0, "end": round(t, 3)})
    return {"ep": EP, "total": round(t, 3), "arrows": arrows, "video": video, "audio": audio, "subtitles": subs, "digits": digits,
            "telops": telops, "panels": panels, "windows": windows, "notes": notes, "blocks": blocks}

# ---------- 字幕 ----------
def build_ass(pl):
    import importlib.util
    spec = importlib.util.spec_from_file_location("v2", P("production/ep01-v2/scripts-v2/build-ass-v2.py"))
    v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)
    ev = []
    for s in pl["subtitles"]:
        text, t0, t1, lab = s["text"], s["start"], s["end"], s["label"]
        if lab in CAUTION:
            ev.append((t0, t1, "Caution", v2.esc(CAUTION[lab]))); continue  # 注意の行は濃緑帯の要約だけ（第2本目と同じ）
        tt = t0
        units = v2.split_long(text)
        if EP == "ep07":  # 2文で40字ちょうど等の単位は文ごとに出す（語の途中で折れないように）
            u2 = []
            for x, w in units:
                if len(x) > 36 and "。" in x[:-1]:
                    ss = [y + "。" for y in x.split("。") if y]; u2 += [(y, w * len(y) / len(x)) for y in ss]
                else: u2.append((x, w))
            units = u2
        for p, w in units:
            lines = v2.wrap2(p); pe = tt + (t1 - t0) * w
            assert all(len(l) <= 20 for l in lines) and len(lines) <= 2, (lab, lines)
            # 第9本目: 足の動き中の掛け声は足（x820〜1110）にかからないよう、足の左に出す
            pos = "{\\an2\\pos(560,1050)}" if (EP == "ep09" or lab in ("s08-heel-cue", "s07-march-cue")) and EP in ("ep09", "ep10") and lab.endswith("-cue") and len(lines) == 1 else ""
            ev.append((tt, pe, "Subtitle" if len(lines) == 2 else "Subtitle1", pos + "\\N".join(v2.esc(l) for l in lines))); tt = pe
    for x in pl["telops"]:  # 腕を真上に上げる段は見出しが指先にかかるので左上へ（2026-12-15監査 06:42〜46）
        pos = "{\\an7\\pos(80,36)}" if x["text"] in TELOP_LEFT else ""
        ev.append((x["start"], x["end"], "ExerciseName", pos + v2.esc(x["text"])))
    for x in pl["notes"]: ev.append((x["start"], x["end"], "NeckNote", v2.esc(x["text"])))
    for x in pl["digits"]: ev.append((x["start"], x["end"], "CountDigit", x["text"]))
    ev.sort(key=lambda e: (e[0], e[2]))
    hdr = open(P("production/ep02/ep02-subtitles.ass")).read().split("[Events]")[0]
    out = P("production", EP, f"{EP}-subtitles.ass")
    open(out, "w").write(hdr + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                         + "\n".join(f"Dialogue: 0,{v2.ass_time(a)},{v2.ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev) + "\n")
    return out

# ---------- 音声 ----------
def build_audio(pl):
    tmp = os.path.join(BUILD, "count-src"); os.makedirs(os.path.join(BUILD, "count-beats"), exist_ok=True)
    subprocess.run(["python3", P("production/ep01-v2/scripts-v2/cut-counts.py"), P("production/ep01-v2/materials/count-master-v1.wav"), tmp],
                   check=True, stdout=subprocess.DEVNULL)
    for i, n in enumerate(["ichi", "ni", "san", "shi"], 1):
        os.replace(os.path.join(tmp, f"count-{i:02d}-{n}.wav"), os.path.join(BUILD, "count-beats", f"count-{i:02d}.wav"))
    if EP in ("ep06", "ep07"):
        # count-master の「いち」は「い」が12dB弱く「ち」に聞こえる（production/voice-reuse-ng.md、dot round4）。
        # 第5本目の小話「一枚…」の文頭 0.27〜0.53秒の「いち」に差し替え。数の声と同じ ×4 で置く（実測で他の数と同じ大きさ）
        x, sr = wav(P("production/ep05/voice/s-talk2-05.wav")); y = x[int(0.27 * sr):int(0.53 * sr)].copy(); n = int(0.01 * sr)
        y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
        with wave.open(os.path.join(BUILD, "count-beats", "count-01.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
    buf = np.zeros(int(pl["total"] * SR) + SR); fade = int(0.005 * SR)
    for e in pl["audio"]:
        x, sr = wav(P(e["file"]))
        if sr != SR:
            x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
        a = int(e["a"] * SR); b = len(x) if e["b"] is None else int(e["b"] * SR); y = x[a:b].copy()
        if a > 0: y[:fade] *= np.linspace(0, 1, fade)
        if b < len(x): y[-fade:] *= np.linspace(1, 0, fade)
        y *= e.get("gain", 1.0); s = int(round(e["start"] * SR)); assert s >= 0, e
        buf[s:s + len(y)] += y[:len(buf) - s]
    buf = buf[:int(pl["total"] * SR)]; pk = np.abs(buf).max()
    if pk > 0.95: buf *= 0.95 / pk
    mix = os.path.join(BUILD, f"{EP}-audio-mix.wav")
    with wave.open(mix, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    norm = os.path.join(BUILD, f"{EP}-audio-norm.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", "loudnorm=I=-14.6:TP=-1.0:LRA=11,aresample=48000,"
                    "alimiter=limit=0.80:level=disabled:attack=2:release=50", "-ar", "48000", "-ac", "1", "-t", str(pl["total"]), norm], check=True)
    return norm

# ---------- 映像 ----------
def ff(args): subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, check=True)

def nfr(a, d): return round((a + d) * FPS) - round(a * FPS)

def build_video(pl):
    seg = os.path.join(BUILD, "segments"); os.makedirs(seg, exist_ok=True); lst = []
    for i, v in enumerate(pl["video"]):
        out = os.path.join(seg, f"seg-{i:03d}.mp4"); n = nfr(v["start"], v["dur"])
        if v["kind"] == "hold":  # 前で待機: 頭0.8秒（静止部分）を行き来
            H = v.get("hold", 0.8); k = int(v["dur"] // (2 * H)) + 1
            fl = (f"[0:v]fps={FPS},trim=0:{H},setpts=PTS-STARTPTS,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,"
                  f"loop=loop={k}:size={int(2 * H * FPS)},setpts=N/{FPS}/TB,tpad=stop_mode=clone:stop_duration=1,format=yuv420p")
            ff(["-i", P(v["src"]), "-filter_complex", fl, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", out])
        elif v["kind"] == "idle":
            # 待機は8秒ループ。端数 r を「r/2 進んで r/2 戻る」で頭に入れ、その後に丸ごとのループを k 回。
            # → 始まりも終わりもループの頭（＝各動きクリップの頭・尾と同じ絵）になり、継ぎ目で絵が跳ばない
            L = 8.0; k = int(v["dur"] // L); h = round((v["dur"] - k * L) / 2, 4)
            fl = f"[0:v]fps={FPS},split={3 if k > 0 else 2}[x][y]{'[z]' if k > 0 else ''};[x]trim=0:{h},setpts=PTS-STARTPTS[a];[y]trim=0:{h},setpts=PTS-STARTPTS,reverse[b];"
            fl += (f"[z]loop=loop={k - 1}:size={int(L * FPS)},setpts=N/{FPS}/TB[c];[a][b][c]concat=n=3:v=1:a=0" if k > 0
                   else "[a][b]concat=n=2:v=1:a=0")
            fl += ",tpad=stop_mode=clone:stop_duration=1,format=yuv420p"
            ff(["-i", P(v["src"]), "-filter_complex", fl, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", out])
        else:
            ff(["-i", P(v["src"]), "-vf", f"fps={FPS},tpad=stop_mode=clone:stop_duration=2,format=yuv420p", "-frames:v", str(n),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", out])
        lst.append(out)
    open(os.path.join(BUILD, "segments.txt"), "w").write("".join(f"file '{p}'\n" for p in lst))
    out = os.path.join(BUILD, f"{EP}-main-silent.mp4")
    ff(["-f", "concat", "-safe", "0", "-i", os.path.join(BUILD, "segments.txt"), "-c", "copy", out])
    return out

def band(text, path):
    im = Image.new("RGBA", (460, 56), (0x2F, 0x42, 0x30, 255)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 36, index=0); bb = d.textbbox((0, 0), text, font=f)
    d.text(((460 - (bb[2] - bb[0])) / 2 - bb[0], (56 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill="white"); im.save(path)

def build_overlays(pl):
    od = os.path.join(BUILD, "overlays"); os.makedirs(od, exist_ok=True)
    bp, bw = os.path.join(od, "band-panel.png"), os.path.join(od, "band-window.png")
    band("今ここを使ってます", bp); band("動かし方の見本", bw)
    mat = P("production/ep01-v3/materials"); meta = []
    x0, y0, x1, y1 = LABEL_BOX
    ends = [g["onsets"][-1] + g["period"] for g in pl["panels"]]
    for i, g in enumerate(pl["panels"]):
        per = g["period"]; n = len(g["onsets"])
        # 直前のパネルと続く（ひねりの右左交互など）ときは予告の1.5秒を付けない
        pv = 0.0 if any(abs(e - g["onsets"][0]) < 0.6 for e in ends[:i]) else 1.5
        if EP in ("ep05", "ep06", "ep07") or (EP == "ep10" and g["m"] in MUSCLE):
            f, flip = MUSCLE[g["m"]]; src = P("production/materials/muscle", f); a0, b0, a1, b1 = MUSCLE_LABEL
            # 反転: 上の帯（文字の段、体は首と肩の頭だけでほぼ左右対称）は元の絵のまま、下だけ反転する
            lab = (f"[0:v]split[a][b];[a]hflip[f];[b]crop=800:{b1}:0:0[top];[f][top]overlay=0:0," if flip else "[0:v]")
            fl = (f"{lab}fps={FPS},trim=0:{per},setpts=PTS-STARTPTS,split=2[c][s];"
                  f"[s]trim=end_frame=1,tpad=stop_mode=clone:stop_duration={max(pv, 0.04)},trim=0:{max(pv, 0.04)},setpts=PTS-STARTPTS[pv];"
                  f"[c]loop=loop={n - 1}:size={round(per * FPS)},setpts=N/{FPS}/TB[r];"
                  + (f"[pv][r]concat=n=2:v=1:a=0," if pv > 0 else "[pv]nullsink;[r]") + "scale=460:460:flags=lanczos,format=yuv420p[out]")
            out = os.path.join(od, f"panel-{i + 1:02d}-{g['m']}.mp4")
            ff(["-i", src, "-filter_complex", fl, "-map", "[out]", "-c:v", "libx264", "-crf", "16", "-r", str(FPS), out])
            meta.append({"file": out, "start": round(g["onsets"][0] - pv, 3), "end": round(g["onsets"][-1] + per, 3), "pos": PANEL_POS.get(g["m"], (1420, 40))})
            continue
        f, flip = PANEL[g["m"]]
        src = os.path.join(mat, f)
        lab = (f"[0:v]split[a][b];[a]hflip[f];[b]crop={x1 - x0}:{y1 - y0}:{x0}:{y0}[lab];[f][lab]overlay={800 - x1}:{y0}," if flip else "[0:v]")
        fl = (f"{lab}fps={FPS},trim=0:{per},setpts=PTS-STARTPTS,split=2[c][s];"
              f"[s]trim=end_frame=1,tpad=stop_mode=clone:stop_duration={pv},trim=0:{pv},setpts=PTS-STARTPTS[pv];"
              f"[c]loop=loop={n - 1}:size={round(per * FPS)},setpts=N/{FPS}/TB[r];"
              f"[pv][r]concat=n=2:v=1:a=0,scale=460:460:flags=lanczos,pad=460:516:0:56[p];[p][1:v]overlay=0:0,format=yuv420p[out]")
        out = os.path.join(od, f"panel-{i + 1:02d}-{g['m']}.mp4")
        ff(["-i", src, "-i", bp, "-filter_complex", fl, "-map", "[out]", "-c:v", "libx264", "-crf", "16", "-r", str(FPS), out])
        meta.append({"file": out, "start": round(g["onsets"][0] - pv, 3), "end": round(g["onsets"][-1] + per, 3)})
    for i, w in enumerate(pl["windows"]):
        d = w["end"] - w["start"]
        if w["m"] in FOOTWIN:
            x, y, c = FOOTWIN[w["m"]]; out = os.path.join(od, f"window-{i + 1:02d}-{w['m']}.mp4")
            ff(["-stream_loop", "-1", "-i", P(CLIP[w["m"]]), "-i", bw, "-filter_complex",
                f"[0:v]fps={FPS},crop={c}:{c}:{x}:{y},scale=460:460:flags=lanczos,trim=0:{d},setpts=PTS-STARTPTS,pad=460:516:0:56[p];"
                f"[p][1:v]overlay=0:0,format=yuv420p[out]", "-map", "[out]", "-c:v", "libx264", "-crf", "16", "-r", str(FPS), out])
            meta.append({"file": out, "start": w["start"], "end": w["end"], "pos": (40, 300)}); continue
        if w["m"] in WINDOW_PRE:
            meta.append({"file": P(WINDOW_PRE[w["m"]]), "start": w["start"], "end": w["end"]}); continue
        out = os.path.join(od, f"window-{i + 1:02d}-{w['m']}.mp4")
        ff(["-stream_loop", "-1", "-i", P(WINDOW[w["m"]]), "-i", bw, "-filter_complex",
            f"[0:v]crop=1048:1048:500:330,scale=460:460:flags=lanczos,fps={FPS},trim=0:{d},setpts=PTS-STARTPTS,pad=460:516:0:56[p];"
            f"[p][1:v]overlay=0:0,format=yuv420p[out]", "-map", "[out]", "-c:v", "libx264", "-crf", "16", "-r", str(FPS), out])
        meta.append({"file": out, "start": w["start"], "end": w["end"]})
    if pl.get("arrows"):
        # 横向き小窓の見本は左向き（顔が画面左）なので、前＝左向きの矢印（2026-12-15監査 03:20/03:23 で逆と指摘）
        for name, txt, d in (("fwd", "前へ", -1), ("back", "後ろへ", 1)):
            arrow(txt, d, os.path.join(od, f"arrow-{name}.png"))
    return meta

def arrow(text, d, path):
    """骨盤の前後の大きい矢印（横向き小窓のすぐ下）。d=1 で右向き、-1 で左向き。幅 420"""
    W, H = 420, 170; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    body = [(40, 55), (290, 55), (290, 20), (400, 85), (290, 150), (290, 115), (40, 115)]
    if d < 0: body = [(W - x, y) for x, y in body]
    g.polygon(body, fill=(0xE5, 0x39, 0x1F, 255), outline=(255, 255, 255, 255), width=6)
    f = ImageFont.truetype(FONT, 46, index=0); bb = g.textbbox((0, 0), text, font=f)
    cx = (40 + 290) / 2 if d > 0 else W - (40 + 290) / 2
    g.text((cx - (bb[2] - bb[0]) / 2 - bb[0], 85 - (bb[3] - bb[1]) / 2 - bb[1]), text, font=f, fill="white"); im.save(path)

def pr_card(kind, path):
    """第10本目のPR表記の絵。商品写真・価格は出さない（仕様はメーカー表示、公開前に再確認）"""
    f = lambda n: ImageFont.truetype(FONT, n, index=0)
    if kind == "badge":
        im = Image.new("RGBA", (150, 84), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, 149, 83), 14, fill=(0xC6, 0x28, 0x28, 255), outline=(255, 255, 255, 255), width=4)
        g.text((75, 42), "PR", font=f(52), fill="white", anchor="mm"); im.save(path); return path
    if kind == "open":
        im = Image.new("RGBA", (620, 70), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, 619, 69), 12, fill=(255, 255, 255, 235), outline=(0xC6, 0x28, 0x28, 255), width=4)
        g.rounded_rectangle((10, 10, 90, 59), 8, fill=(0xC6, 0x28, 0x28, 255)); g.text((50, 35), "PR", font=f(34), fill="white", anchor="mm")
        g.text((106, 35), "広告を含みます（後半にイスの紹介）", font=f(30), fill=(0x22, 0x22, 0x22), anchor="lm"); im.save(path); return path
    W, H = 500, 520; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, W - 1, H - 1), 18, fill=(255, 255, 255, 240), outline=(0x2F, 0x42, 0x30, 255), width=5)
    g.rounded_rectangle((0, 0, W - 1, 76), 18, fill=(0x2F, 0x42, 0x30, 255)); g.rectangle((0, 50, W - 1, 76), fill=(0x2F, 0x42, 0x30, 255))
    g.text((W / 2, 39), "イスの紹介（広告）", font=f(38), fill="white", anchor="mm")
    rows = [("YESWOOD", 34, (0x22, 0x22, 0x22)), ("ダイニングチェア Y00S12", 34, (0x22, 0x22, 0x22)),
            ("座面の高さ　45.5cm", 36, (0x2F, 0x42, 0x30)), ("耐荷重　100kg", 36, (0x2F, 0x42, 0x30)), ("座面　オーク無垢の板", 36, (0x2F, 0x42, 0x30))]
    y = 100
    for t, n, c in rows: g.text((32, y), t, font=f(n), fill=c); y += n + 22
    g.line((24, y + 2, W - 24, y + 2), fill=(0xBB, 0xBB, 0xBB), width=2)
    g.text((32, y + 16), "制作者がふだん使っているイス", font=f(28), fill=(0x44, 0x44, 0x44))
    g.text((32, y + 56), "仕様はメーカー表示", font=f(26), fill=(0x66, 0x66, 0x66))
    im.resize((int(W * 1.15), int(H * 1.15)), Image.LANCZOS).save(path); return path  # 小型スマホで読めるよう一段大きく（dot v0検品）

def build_final(pl, ov, ass, norm, main):
    fl, prev = [], "[0:v]"
    props = P("production/ep07/materials/xmas-props-1920.png") if EP == "ep07" else None  # クリスマスの小物（全編、パネルより下。入力は最後＝小窓の次）
    if props: fl.append(f"[0:v][{len(ov) + 2}:v]overlay=0:0[bg0]"); prev = "[bg0]"
    for i, w in enumerate(ov):
        s, e = w["start"], w["end"]; d = e - s
        fl.append(f"[{i + 2}:v]format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st={d - 0.3:.3f}:d=0.3:alpha=1,setpts=PTS-STARTPTS+{s}/TB[o{i}]")
        px, py = w.get("pos", (1420, 40))
        fl.append(f"{prev}[o{i}]overlay={px}:{py}:eof_action=pass:enable='between(t,{s},{e})'[v{i}]"); prev = f"[v{i}]"
    extra = []
    if pl.get("arrows"):  # 6秒周期: 0〜3 前へ、3〜6 後ろへ（各段の0.2秒後から2.6秒）
        od = os.path.join(BUILD, "overlays"); n0 = len(ov) + 2
        for j, (name, ph0) in enumerate((("fwd", 0.0), ("back", 3.0))):
            en = "+".join(f"between(t,{a + ph0 + 0.2:.3f},{a + ph0 + 2.8:.3f})" for a in pl["arrows"])
            extra.append(os.path.join(od, f"arrow-{name}.png"))
            fl.append(f"{prev}[{n0 + j}:v]overlay=1470:495:enable='{en}'[ar{j}]"); prev = f"[ar{j}]"
    if props: assert not extra; extra.append(props)
    if EP == "ep10":  # PR表記: 冒頭0〜10秒の左上、イスの紹介の間は左上「PR」＋右上の仕様カード（production/ep10/script-ep10-final.md）
        od = os.path.join(BUILD, "overlays"); os.makedirs(od, exist_ok=True); n0 = len(ov) + 2 + len(extra)
        sub = {x["label"]: x for x in pl["subtitles"]}; c0 = sub["s07-chair-01"]["start"] - 0.1; c1 = sub["s07-chair-03"]["end"] + 0.2
        for j, (png, xy, a, b) in enumerate(((pr_card("open", os.path.join(od, "pr-open.png")), (30, 150), 0.0, 10.0),
                                            (pr_card("badge", os.path.join(od, "pr-badge.png")), (30, 30), c0, c1),
                                            (pr_card("spec", os.path.join(od, "pr-spec.png")), (1330, 30), c0, c1))):
            extra.append(png); fl.append(f"{prev}[{n0 + j}:v]overlay={xy[0]}:{xy[1]}:enable='between(t,{a:.3f},{b:.3f})'[pr{j}]"); prev = f"[pr{j}]"
    fl.append(f"{prev}subtitles='{ass}'[vout]")
    out = P("production", EP, f"{EP}-assembled-{VER}.mp4")
    cmd = ["-i", main, "-i", norm]
    for w in ov: cmd += ["-i", w["file"]]
    for e in extra: cmd += ["-loop", "1", "-i", e]
    ff(cmd + ["-filter_complex", ";".join(fl), "-map", "[vout]", "-map", "1:a", "-t", str(pl["total"]), "-c:v", "libx264", "-preset", "medium",
              "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    return out

def prep06():
    """第6本目の下ごしらえ -> production/ep06/build/prep/（既にあれば作らない）"""
    d = P(PREP); os.makedirs(d, exist_ok=True)
    E = P("reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4")  # 第1本目 v3-2 の字幕なし本体（人物は反転前）
    FL = "split[ea][eb];[eb]crop=880:1080:520:0,hflip[ef];[ea][ef]overlay=520:0"  # 人物の帯だけ反転＝鏡映し（第2本目と同じ）
    idle0 = f"[1:v]fps={FPS},trim=end_frame=1,tpad=stop_mode=clone:stop_duration=1,trim=0:0.5,setpts=PTS-STARTPTS,format=yuv420p"
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", "-r", str(FPS)]
    def mk(name, args):
        out = os.path.join(d, name)
        if not os.path.exists(out): ff(args + enc + [out])
    for k, (src, b) in CUT06.items():
        out = os.path.join(d, k + ".wav")
        if not os.path.exists(out):
            x, sr = wav(os.path.join(VOICE, src + ".wav")); y = x[:int(b * sr)].copy(); n = int(0.03 * sr); y[-n:] *= np.linspace(1, 0, n)
            with wave.open(out, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
    # 腕を前から上へ: E 306〜312（上げ2・止め1・下ろし3）を1.5倍速 = 4秒（上げ1.33・止め0.67・下ろし2、せいたろう決定の4秒周期）
    mk("arms-front-4s.mp4", ["-ss", "306.0", "-t", "6.0", "-i", E, "-filter_complex", f"[0:v]fps={FPS},{FL},setpts=PTS/1.5,fps={FPS},format=yuv420p", "-frames:v", "120"])
    # 太もも→体の横（E 302.8〜304.6）。頭0.5秒でPC待機の絵から溶かす（Eと待機の絵がわずかに違うため）
    mk("arms-in.mp4", ["-ss", "302.8", "-t", "1.8", "-i", E, "-i", P(IDLE), "-filter_complex",
                       f"{idle0}[a];[0:v]fps={FPS},{FL},format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]xfade=transition=fade:duration=0.5:offset=0,format=yuv420p", "-frames:v", "54"])
    # 体の横→太もも（E 330.4〜331.6 を0.5倍速 = 2.4秒、Eでは0.4秒で速すぎる）。終わり0.5秒でPC待機へ溶かす
    mk("arms-out.mp4", ["-ss", "330.4", "-t", "1.2", "-i", E, "-i", P(IDLE), "-filter_complex",
                        f"{idle0}[b];[0:v]fps={FPS},{FL},setpts=2*PTS,fps={FPS},format=yuv420p,tpad=stop_mode=clone:stop_duration=1[a];[a][b]xfade=transition=fade:duration=0.5:offset=1.9,format=yuv420p", "-frames:v", "72"])
    for nm, src, a in (("sh-front-a", "normal-front-10s", 0), ("sh-front-b", "normal-front-10s", 5), ("sh-back-a", "normal-back-10s", 0), ("sh-back-b", "normal-back-10s", 5)):
        mk(nm + ".mp4", ["-i", P(M7, src + "-1080p.mp4"), "-vf", f"fps={FPS},trim={a}:{a + 5},setpts=PTS-STARTPTS,format=yuv420p", "-frames:v", "150"])
    # 前回しの終わり（円の上）→ 戻り。前回しの「抜け」素材が無いので、頭0.4秒で溶かす（差 0.7/255）
    mk("sh-front-to-return.mp4", ["-ss", "4.966", "-i", P(M7, "normal-front-10s-1080p.mp4"), "-i", P(M7, "return-normal-5s-1080p.mp4"), "-filter_complex",
                                  f"[0:v]fps={FPS},trim=end_frame=1,tpad=stop_mode=clone:stop_duration=1,trim=0:0.4,setpts=PTS-STARTPTS,format=yuv420p[a];"
                                  f"[1:v]fps={FPS},format=yuv420p[b];[a][b]xfade=transition=fade:duration=0.4:offset=0,format=yuv420p", "-frames:v", "150"])
    # 準備（太もも→肩）→ 後ろ回し。後ろの「入り」素材が無いので、準備の終わり0.4秒で後ろ回しの頭の絵へ溶かす
    mk("sh-setup-to-back.mp4", ["-i", P(M7, "setup-normal-8s-1080p.mp4"), "-i", P(M7, "normal-back-10s-1080p.mp4"), "-filter_complex",
                                f"[0:v]fps={FPS},format=yuv420p[a];[1:v]fps={FPS},trim=end_frame=1,tpad=stop_mode=clone:stop_duration=1,trim=0:0.5,setpts=PTS-STARTPTS,format=yuv420p[b];"
                                f"[a][b]xfade=transition=fade:duration=0.4:offset=7.6,format=yuv420p", "-frames:v", "240"])

def prep07():
    d = P(PREP); os.makedirs(d, exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", "-r", str(FPS)]
    def mk(name, args):
        out = os.path.join(d, name)
        if not os.path.exists(out): ff(args + enc + [out])
    mk("grip-8s.mp4", ["-i", P(CLIP["grip"]), "-vf", f"fps={FPS},setpts=2*PTS,fps={FPS},format=yuv420p", "-frames:v", "240"])  # ゆっくりグーパー＝0.5倍
    idle0 = f"fps={FPS},trim=end_frame=1,tpad=stop_mode=clone:stop_duration=1,trim=0:1.0,setpts=PTS-STARTPTS,format=yuv420p"
    # 仮: 待機 ⇔ ボールをはさんだ絵を0.6秒で溶かす（PC の ball-in/out-3s が届けば使わない）
    mk("ball-in-tmp.mp4", ["-i", P(IDLE), "-i", P(CLIP["ball"]), "-filter_complex",
                           f"[0:v]{idle0}[a];[1:v]{idle0}[b];[a][b]xfade=transition=fade:duration=0.6:offset=0.2,format=yuv420p", "-frames:v", "36"])
    mk("ball-out-tmp.mp4", ["-i", P(CLIP["ball"]), "-i", P(IDLE), "-filter_complex",
                            f"[0:v]{idle0}[a];[1:v]{idle0}[b];[a][b]xfade=transition=fade:duration=0.6:offset=0.2,format=yuv420p", "-frames:v", "36"])
    # PC 書き出しの出入り: 待機（ep03 idle）との境目を溶かす。ball-out はボールが残る→待機で消えるので 0.5 秒、ほかは 0.3 秒
    B7 = "reports/ep07-ball/"
    hold = lambda sec: f"fps={FPS},trim=end_frame=1,tpad=stop_mode=clone:stop_duration={sec},trim=0:{sec},setpts=PTS-STARTPTS,format=yuv420p"
    for src, out, fade, n in (("ball-in-3s.mp4", "ball-in-pc.mp4", 0.3, 90), ("elbow-in-2s.mp4", "elbow-in-pc.mp4", 0.3, 60)):
        if os.path.exists(P(B7, src)):  # 頭: 待機の絵 → クリップ
            mk(out, ["-i", P(IDLE), "-i", P(B7, src), "-filter_complex",
                     f"[0:v]{hold(fade)}[a];[1:v]fps={FPS},format=yuv420p[b];[a][b]xfade=transition=fade:duration={fade}:offset=0,format=yuv420p", "-frames:v", str(n)])
    for src, out, fade, n in (("ball-out-3s.mp4", "ball-out-pc.mp4", 0.5, 90), ("elbow-out-2s.mp4", "elbow-out-pc.mp4", 0.3, 60)):
        if os.path.exists(P(B7, src)):  # 尻: クリップ → 待機の絵
            mk(out, ["-i", P(B7, src), "-i", P(IDLE), "-filter_complex",
                     f"[0:v]fps={FPS},format=yuv420p[a];[1:v]{hold(1)}[b];[a][b]xfade=transition=fade:duration={fade}:offset={n / FPS - fade},format=yuv420p", "-frames:v", str(n)])

if __name__ == "__main__":
    if EP == "ep06": prep06()
    if EP == "ep07": prep07()
    if EP == "ep10" and not os.path.exists(P(CLIP["grip-slow"])):
        os.makedirs(P("production/ep07/build/prep"), exist_ok=True)
        ff(["-i", P(CLIP["grip"]), "-vf", f"fps={FPS},setpts=2*PTS,fps={FPS},format=yuv420p", "-frames:v", "240",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-an", "-r", str(FPS), P(CLIP["grip-slow"])])
    pl = plan06() if EP in ("ep06", "ep07", "ep09", "ep10") else plan(); json.dump(pl, open(os.path.join(BUILD, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for b in pl["blocks"]: print(f"| {int(b['start'] // 60)}:{b['start'] % 60:05.2f} | {b['dur']:6.1f} | {b['name']} |")
    print("TOTAL", pl["total"], "talk placeholders:", len(pl["notes"]))
    if "--plan-only" in sys.argv: sys.exit()
    ass = build_ass(pl); norm = build_audio(pl)
    if "--reuse-video" in sys.argv:  # 字幕・音声だけ直したとき（映像の並びが同じ場合のみ）
        main = os.path.join(BUILD, f"{EP}-main-silent.mp4"); od = os.path.join(BUILD, "overlays")
        ov = json.load(open(os.path.join(BUILD, "overlays.json")))
    elif "--reuse-main" in sys.argv:  # 本体映像は同じで、小窓・パネルだけ作り直すとき
        main = os.path.join(BUILD, f"{EP}-main-silent.mp4"); ov = build_overlays(pl)
        json.dump(ov, open(os.path.join(BUILD, "overlays.json"), "w"), indent=1)
    else:
        main = build_video(pl); ov = build_overlays(pl); json.dump(ov, open(os.path.join(BUILD, "overlays.json"), "w"), indent=1)
    print("wrote", build_final(pl, ov, ass, norm, main))
