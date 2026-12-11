#!/usr/bin/env python3
"""第2本目 組み立て計画 -> production/ep02/build/plan-ep02.json

時刻表は案A（reviews/ep02-motion/timetable-ep02.md / timetable-addendum.md）:
  行間0.5秒・ブロック境界2.0秒・深呼吸10秒周期・肩回し通常5秒/周・肩すくめ2セット目6回・腕上げ9回。
映像の出どころ:
  C = Codex 第2本目クリップ（reports/ep02-motion/、すでに人物だけ鏡映し済み）→ そのまま使う
  E = 第1本目 v3-2 本編（reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4、鏡映しなし）
      → 背景が x=520〜1400 で左右対称なので、この帯だけ水平反転して人物だけ鏡映しと同等にする
肩回しの映像は SHOULDER に集約（あとで振幅修正版に差し替えるときはここだけ直す）。"""
import json, os, wave, numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
V = os.path.join(HERE, "voice")
BUILD = os.path.join(HERE, "build")
E = "reports/ep01-v3-breath-fix/ep01-v3-2-retimed-1080p.mp4"
M = "reports/ep02-motion/"
GAP, TR = 0.5, 2.0

# ---- 肩回しの素材（差し替え点）。E の時刻は第1本目の本編秒。----
M7 = M + "07-shoulder-x3-v2/"  # v2: 振幅×3作り直し版（PC側Claude、まばたき・呼吸入り、鏡映し済み）
M8 = M + "08-idle-neck-shrug/"  # v2: 首・肩すくめ まばたき・呼吸入り（PC側Claude、鏡映し済み）
SHOULDER = {
    "setup": (M7 + "setup-normal-8s-1080p.mp4", 0.0, 8.0),         # 太もも→両手を肩へ（×3モデル、中立で終わる）
    "return": (M7 + "return-normal-5s-1080p.mp4", 0.0, 5.0),       # 肩→太もも
    "slow_setup": (M7 + "setup-slow-8s-1080p.mp4", 0.0, 8.0),
    "slow_return": (M7 + "return-slow-5s-1080p.mp4", 0.0, 5.0),
    "normal_in": (M7 + "normal-in-5s-1080p.mp4", 0.0, 5.0),        # 前1周目（中立から入る、5秒/周）
    "normal_front": (M7 + "normal-front-10s-1080p.mp4", 0.0, 10.0),  # 前 定常2周
    "normal_front_half": (M7 + "normal-front-10s-1080p.mp4", 0.0, 5.0),
    "normal_back": (M7 + "normal-back-10s-1080p.mp4", 0.0, 10.0),
    "normal_back_half": (M7 + "normal-back-10s-1080p.mp4", 0.0, 5.0),
    "normal_out": (M7 + "normal-out-5s-1080p.mp4", 0.0, 5.0),      # 後ろ最終周→中立
    "slow_in": (M7 + "slow-in-8s-1080p.mp4", 0.0, 8.0),
    "slow_front": (M7 + "slow-front-8s-1080p.mp4", 0.0, 8.0),
    "slow_back": (M7 + "slow-back-8s-1080p.mp4", 0.0, 8.0),
    "slow_out": (M7 + "slow-out-8s-1080p.mp4", 0.0, 8.0),
}
# 窓（動かし方の見本）: 第1本目の肩回し窓素材（肘を大きく描いた 2048 レンダー＋矢印）。ローカル秒 = 本編秒 − 194
SHOULDER_WIN = {"clean": "reports/ep01-v3-zoom-windows/video/03_shoulders-clean-2048.mp4",
                "front": (8.0, 24.0, "reports/ep01-v3-zoom-windows/overlays/03_shoulders-g1-integrated.png"),
                "back": (27.0, 43.0, "reports/ep01-v3-zoom-windows/overlays/03_shoulders-g2-integrated.png"),
                "crop": (594, 340, 860, 860)}  # 第1本目(1088)より肘に寄せる

TEXT = {
 "s00-opening-01": "おはようございます。セッちゃんのイス体操です。",
 "s00-opening-02": "今日は、肩と首をゆっくり動かす10分です。",
 "s00-opening-03": "冬は、ゆずの香りが楽しみです。",
 "s00-opening-04": "無理せんでええよ、できた分だけ。今日もご一緒しましょう。",
 "s01-cautions-01": "始める前に、いつものお約束です。",
 "s01-cautions-02": "痛いところは、今日はお休み。気分が悪くなったら、すぐ休みましょう。",
 "s01-cautions-03": "治療中の方は、お医者さんと相談してからにしてくださいね。",
 "s01-cautions-04": "イスは、ぐらぐらしない、しっかりしたものを。お水も近くに置いてくださいね。",
 "s01-cautions-05": "では、イスに浅く座って、背筋をすっと伸ばしましょう。",
 "s01-cautions-06": "足の裏を床にぺったりつけて、両手は太ももの上に楽に置きます。",
 "s02-breath-01": "まず、深呼吸を三回。鼻からゆっくり吸って、口からゆっくり吐きます。",
 "s03-neck-turn-01": "次は、首を横に向けます。肩は正面のまま、痛くないところまでで大丈夫です。",
 "s03-neck-turn-02": "右を向いて。", "s03-neck-turn-03": "今度は左へ。",
 "s03-neck-turn-04": "もう一度、右へ。", "s03-neck-turn-05": "左へ。",
 "s03-neck-turn-06": "肩の力を抜いて、ひと休み。",
 "s03-neck-turn-hold": "そのまま。", "s03-neck-turn-return": "正面に戻します。",
 "s04-shoulders1-01": "次は肩です。両手を肩にのせて、肘で円を描くように回します。",
 "s04-shoulders1-02": "前に四回。", "s04-shoulders1-03": "後ろに四回。",
 "s04-shoulders1-04": "両手を下ろして、太ももの上に置きましょう。",
 "s05-shrug1-01": "肩を、耳に近づけるように上げます。下ろすときは、ストンと力を抜きましょう。",
 "s06-arms-01": "腕を、体の横からゆっくり上げます。肩の高さまでで大丈夫です。痛い方は、上がるところまでにしましょう。",
 "s07-neck-tilt-01": "次は、首を左右にゆっくり倒します。耳を肩に少し近づけるくらいで、手で引っ張らず、痛くないところまでで大丈夫です。",
 "s07-neck-tilt-02": "右へ倒して。", "s07-neck-tilt-03": "左へ倒して。",
 "s07-neck-tilt-04": "もう一度、右へ倒して。", "s07-neck-tilt-05": "左へ倒して。",
 "s07-neck-tilt-return": "戻します。",
 "s08-shoulders2-01": "もう一度、肩を回しましょう。両手を肩にのせて。",
 "s08-shoulders2-02": "両手を下ろしましょう。",
 "s08-shoulders2-03": "回すのは、得意なんです。回覧板も、すぐ回します。",
 "s09-shrug2-01": "もう一度、肩すくめです。今度は、上げたところで少し止まります。",
 "s09-shrug2-02": "息は止めずに、呼吸は続けてくださいね。",
 "s10-shoulders-slow-01": "最後に、肩をゆっくり回します。両手を肩にのせましょう。",
 "s10-shoulders-slow-02": "息は楽に続けてくださいね。",
 "s10-shoulders-slow-03": "前に、二回。", "s10-shoulders-slow-04": "後ろに、二回。",
 "s10-shoulders-slow-05": "はい、両手を太ももへ。ひと休みしましょう。",
 "s11-cooldown-01": "仕上げに、深呼吸を三回します。",
 "s11-cooldown-02": "はい、体の力を抜いて、少し休みましょう。",
 "s12-closing-01": "今日の体操は、これでおしまいです。",
 "s12-closing-02": "今日も、できたね。ご一緒できて、うれしかったです。",
 "s12-closing-03": "体操仲間の、ふし友のみなさん。よかったら、コメントに『やったよ』と教えてください。一言だけでも、うれしいです。",
 "s12-closing-04": "次回は、膝をいたわる日。膝伸ばしと足首の10分です。月・水・金の朝7時、いつもの時間に会いましょう。",
 "s12-closing-05": "それでは、セッちゃんでした。今日も一日、元気でね。",
}
# 区切りの入った掛け声（ファイル内の無音で分割。値は (切り口秒, その部分の文言) の並び）
CUE = {
 "s02-breath-cue": [(0.0, "吸ってー、"), (1.35, "吐いてー。")],
 "s05-shrug1-cue": [(0.0, "上げてー、"), (0.98, "下ろしてー。")],
 "s09-shrug2-cue": [(0.0, "上げてー、"), (1.09, "そのまま、"), (2.02, "下ろしてー。")],
}
SPEECH_ON = {"s02-breath-cue": [0.51, 1.55], "s05-shrug1-cue": [0.34, 1.06], "s09-shrug2-cue": [0.34, 1.29, 2.11]}

def dur(name):
    with wave.open(os.path.join(V, name + ".wav")) as w:
        return w.getnframes() / w.getframerate()

def lead(name):
    """ファイル先頭の無音（発話開始まで）。キューを動きの開始に合わせるのに使う"""
    with wave.open(os.path.join(V, name + ".wav")) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    hop = int(0.01 * sr)
    e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(e + 1e-9)
    return float(np.argmax(db > db.max() - 35)) / 100

class Plan:
    def __init__(self):
        self.t = 0.0; self.video = []; self.audio = []; self.subs = []; self.telops = []; self.notes = []
        self.digits = []; self.windows = []; self.idle_cur = 0.3; self.marks = []

    # ---- 映像 ----
    def clip(self, src, a, b, out_dur=None, mirror=None, tag=""):
        d = out_dur if out_dur else b - a
        self.video.append({"src": src, "in": round(a, 3), "out": round(b, 3), "start": round(self.t, 3), "dur": round(d, 3),
                           "mirror": (src == E) if mirror is None else mirror, "tag": tag})
        self.t += d

    def xfade(self):
        """直前の区間の最後のコマから、いま追加した区間へ溶かす（構えの違いのなじませ）"""
        a, b = self.video[-2], self.video[-1]
        last = a["in"] if a.get("freeze") else a["out"] - 2.0 / 30 * (a["out"] - a["in"]) / a["dur"]
        b["xfade_from"] = [a["src"], round(last, 4), a["mirror"]]

    def idle(self, d, tag="idle"):
        """第1本目の冒頭（0〜85秒、太もも上の待機。呼吸・まばたきのアイドル入り）を順に使う"""
        while d > 1e-6:
            if self.idle_cur + 0.5 > 84.5:
                self.idle_cur = 0.3
            take = min(d, 84.5 - self.idle_cur)
            self.clip(E, self.idle_cur, self.idle_cur + take, tag=tag)
            self.idle_cur += take; d -= take

    def hold(self, src, at, d, tag="hold"):
        """1フレームの静止（両手を肩にのせた構えの間だけ。2秒以内）"""
        self.video.append({"src": src, "in": at, "out": at, "start": round(self.t, 3), "dur": round(d, 3), "mirror": src == E,
                           "freeze": True, "tag": tag})
        self.t += d

    # ---- 音声・字幕 ----
    def say(self, name, t, text=None, src_in=0.0, src_out=None, sub=True):
        self.audio.append({"file": f"production/ep02/voice/{name}.wav", "start": round(t, 3), "src_in": src_in, "src_out": src_out,
                           "label": name})
        d = (src_out if src_out is not None else dur(name)) - src_in
        if sub:
            self.subs.append({"label": name, "text": text or TEXT[name], "start": round(t + 0.1, 3), "end": round(t + d, 3)})
        return t + d

    def lines(self, names, t):
        for n in names:
            t = self.say(n, t) + GAP
        return t

    def cue(self, name, part_times):
        """分割キュー: part_times[i] = その部分の発話を始めたい本編秒"""
        parts = CUE[name]; full = dur(name)
        for i, (a, text) in enumerate(parts):
            b = parts[i + 1][0] if i + 1 < len(parts) else None
            on = SPEECH_ON[name][i] - a
            self.say(name, part_times[i] - on, text=text, src_in=a, src_out=b)

    def count(self, n, t, end, word=None):
        """カウント: 回す種目だけ。数字は右下、声と同期（拍の頭〜次の拍の直前）"""
        if word:
            self.say(word, t - lead(word), sub=False)
        else:
            self.audio.append({"file": f"production/ep02/build/count-beats/count-{n:02d}.wav", "start": round(t, 3),
                               "src_in": 0.0, "src_out": None, "label": f"count-{n}"})
        self.digits.append({"text": str(n), "start": round(t, 3), "end": round(end - 0.1, 3)})

    def telop(self, text, a, b, style="ExerciseName"):
        self.telops.append({"text": text, "start": round(a, 3), "end": round(b, 3), "style": style})

    def mark(self, name):
        self.marks.append({"block": name, "start": round(self.t, 3)})

def build():
    p = Plan()
    # 0 挨拶
    p.mark("挨拶"); s = p.t
    end = p.lines(["s00-opening-01", "s00-opening-02", "s00-opening-03", "s00-opening-04"], 0.4)
    p.idle(end - s)
    # 1 諸注意
    p.idle(TR - GAP); p.mark("諸注意"); s = p.t
    end = p.lines(["s01-cautions-0%d" % i for i in range(1, 7)], s)
    p.idle(end - s)
    # 2 深呼吸（10秒周期、第1本目の深呼吸1周期 8秒 → ×1.25）
    p.idle(TR - GAP); p.mark("深呼吸"); s = p.t
    end = p.lines(["s02-breath-01"], s); p.idle(end - s)
    b0 = p.t
    for k in range(3):
        t0 = p.t
        p.cue("s02-breath-cue", [t0 + 0.05, t0 + 5.0])
        p.clip(E, 105.7, 113.7, out_dur=10.0, tag="breath")
    p.telop("深呼吸", s, p.t)
    # 3 首を横に向ける（C、40秒）
    p.idle(TR); p.mark("首を横に向ける"); s = p.t
    end = p.lines(["s03-neck-turn-01"], s); p.idle(end - s)
    c0 = p.t
    for k, nm in enumerate(["s03-neck-turn-02", "s03-neck-turn-03", "s03-neck-turn-04", "s03-neck-turn-05"]):
        r = c0 + 10 * k
        p.say(nm, r - lead(nm))
        p.say("s03-neck-turn-hold", r + 3 - lead("s03-neck-turn-hold"))
        p.say("s03-neck-turn-return", r + 7 - lead("s03-neck-turn-return"))
    p.clip(M8 + "neck-turn-40s-1080p.mp4", 0, 40, tag="neck-turn")
    p.windows.append({"kind": "neck", "src": M8 + "neck-turn-40s-1080p.mp4", "src_in": 0, "src_out": 40,
                      "start": c0, "end": c0 + 40, "crop": [740, 90, 450, 450]})
    s2 = p.t
    end = p.lines(["s03-neck-turn-06"], s2 + 0.2); p.idle(end - s2)
    p.telop("首を横に向ける", s, p.t); p.notes.append({"text": "肩は正面のまま、痛くないところまで", "start": s, "end": p.t})
    # 4 肩回し 1回目（通常 5秒/周）
    p.idle(TR); shoulders(p, "s04-shoulders1-01", "s04-shoulders1-04", 1)
    # 5 肩すくめ 1セット目（C 通常6秒 ×8）
    p.idle(TR); p.mark("肩すくめ"); s = p.t
    end = p.lines(["s05-shrug1-01"], s); p.idle(end - s)
    for k in range(8):
        t0 = p.t
        p.cue("s05-shrug1-cue", [t0 + 0.05, t0 + 2.67])
        p.clip(M8 + "shrug-normal-6s-1080p.mp4", 0, 6, tag="shrug")
    p.telop("肩すくめ", s, p.t)
    # 6 腕上げ（横）9回（第1本目の深呼吸1周期＝横に開いて肩の高さ、8秒 → 6秒に詰める）
    p.idle(TR); p.mark("腕上げ（横）"); s = p.t
    end = p.lines(["s06-arms-01"], s); p.idle(end - s)
    for k in range(9):
        t0 = p.t
        p.cue("s05-shrug1-cue", [t0 + 0.05, t0 + 3.0])
        p.clip(E, 105.7, 113.7, out_dur=6.0, tag="arms-side")
    p.telop("腕上げ（横）", s, p.t)
    # 7 首を横に倒す（C、40秒）
    p.idle(TR); p.mark("首を横に倒す"); s = p.t
    end = p.lines(["s07-neck-tilt-01"], s); p.idle(end - s)
    c0 = p.t
    for k, nm in enumerate(["s07-neck-tilt-02", "s07-neck-tilt-03", "s07-neck-tilt-04", "s07-neck-tilt-05"]):
        r = c0 + 10 * k
        p.say(nm, r - lead(nm))
        p.say("s03-neck-turn-hold", r + 3 - lead("s03-neck-turn-hold"))
        p.say("s07-neck-tilt-return", r + 7 - lead("s07-neck-tilt-return"))
    p.clip(M8 + "neck-tilt-40s-1080p.mp4", 0, 40, tag="neck-tilt")
    p.windows.append({"kind": "neck", "src": M8 + "neck-tilt-40s-1080p.mp4", "src_in": 0, "src_out": 40,
                      "start": c0, "end": c0 + 40, "crop": [740, 90, 450, 450]})
    p.idle(1.0)
    p.telop("首を横に倒す", s, p.t); p.notes.append({"text": "手で引っ張らず、痛くないところまで", "start": s, "end": p.t})
    # 8 肩回し 2回目＋笑い
    p.idle(TR); shoulders(p, "s08-shoulders2-01", "s08-shoulders2-02", 2)
    s2 = p.t
    end = p.say("s08-shoulders2-03", s2 + 0.3); p.idle(end - s2 + 1.0)
    # 9 肩すくめ 2セット目・保持版 6回
    p.idle(TR); p.mark("肩すくめ（止める）"); s = p.t
    end = p.lines(["s09-shrug2-01", "s09-shrug2-02"], s); p.idle(end - s)
    for k in range(6):
        t0 = p.t
        p.cue("s09-shrug2-cue", [t0 + 0.05, t0 + 1.75, t0 + 4.0])
        p.clip(M8 + "shrug-hold-6s-1080p.mp4", 0, 6, tag="shrug-hold")
    p.telop("肩すくめ（止める）", s, p.t)
    # 10 肩回し ゆっくり版（8秒/周、前後各2周）
    p.idle(TR); slow_circles(p)
    # 11 クールダウン深呼吸（第1本目のクールダウン1周期 8秒 → 10秒）
    p.idle(TR); p.mark("深呼吸（仕上げ）"); s = p.t
    end = p.lines(["s11-cooldown-01"], s); p.idle(end - s)
    for k in range(3):
        t0 = p.t
        p.cue("s02-breath-cue", [t0 + 0.05, t0 + 5.0])
        p.clip(E, 545.0, 553.0, out_dur=10.0, tag="breath-cool")
    s2 = p.t
    end = p.lines(["s11-cooldown-02"], s2 + 0.3); p.idle(end - s2)
    p.telop("深呼吸", s, p.t)
    # 12 締め
    p.idle(TR); p.mark("締め"); s = p.t
    end = p.lines(["s12-closing-0%d" % i for i in range(1, 6)], s)
    p.idle(end - s + 1.5)
    return p

def shoulders(p, intro, outro, n):
    """肩回し 通常版 v2: 準備8秒（E）→ 前4周（5秒/周）→ 止まらずに後ろ4周 → 戻り5秒（E）"""
    p.mark("肩回し%d" % n); s = p.t
    p.say(intro, s + 0.1)
    p.say("s04-shoulders1-02", s + 8.0 - dur("s04-shoulders1-02") - 0.1)
    p.clip(*SHOULDER["setup"], tag="sh-setup")
    for g, keys in enumerate([["normal_in", "normal_front", "normal_front_half"], ["normal_back", "normal_back_half", "normal_out"]]):
        g0 = p.t
        for k in range(4):
            p.count(k + 1, g0 + 5 * k, g0 + 5 * (k + 1))
        for key in keys:
            p.clip(*SHOULDER[key], tag="sh-" + key)
        win = SHOULDER_WIN["front" if g == 0 else "back"]
        p.windows.append({"kind": "shoulder", "src": SHOULDER_WIN["clean"], "src_in": win[0], "src_out": win[1],
                          "overlay": win[2], "arrow": "front" if g == 0 else "back", "start": g0, "end": g0 + 20.0,
                          "crop": list(SHOULDER_WIN["crop"])})
        if g == 0:  # 4周目の「よん」のあと、切り替えの直前に「後ろに四回」
            p.say("s04-shoulders1-03", p.t - dur("s04-shoulders1-03") - 0.3)
    r0 = p.t
    p.say(outro, r0 + 0.2)
    p.clip(*SHOULDER["return"], tag="sh-return")
    p.telop("肩回し", s, p.t)

def slow_circles(p):
    """ゆっくり版 v2: 準備 →（構えで「前に、二回」）→ 前2周 → 止まらずに後ろ2周（切替前に「後ろに、二回」）→ 戻り"""
    p.mark("肩回し（ゆっくり）"); s = p.t
    p.say("s10-shoulders-slow-01", s + 0.1)
    p.say("s10-shoulders-slow-02", s + 0.1 + dur("s10-shoulders-slow-01") + GAP)
    p.clip(*SHOULDER["slow_setup"], tag="sl-setup")
    h0 = p.t
    end = p.say("s10-shoulders-slow-03", h0 + 0.1)
    p.hold(SHOULDER["slow_in"][0], 0.0, round(end - h0 + 0.3, 3), tag="sl-hold")
    for g, (keys, wk) in enumerate([(["slow_in", "slow_front"], "front"), (["slow_back", "slow_out"], "back")]):
        g0 = p.t
        p.count(1, g0, g0 + 8, word="count-ichi"); p.count(2, g0 + 8, g0 + 16, word="count-ni")
        for key in keys:
            p.clip(*SHOULDER[key], tag="sl-" + key)
        win = SHOULDER_WIN[wk]
        p.windows.append({"kind": "shoulder", "src": SHOULDER_WIN["clean"], "src_in": win[0], "src_out": win[0] + 8.0,
                          "overlay": win[2], "arrow": wk, "start": g0, "end": g0 + 16.0, "crop": list(SHOULDER_WIN["crop"])})
        if g == 0:
            p.say("s10-shoulders-slow-04", p.t - dur("s10-shoulders-slow-04") - 0.6)
    r0 = p.t
    p.say("s10-shoulders-slow-05", r0 + 0.2)
    p.clip(*SHOULDER["slow_return"], tag="sl-return")
    p.idle(1.5)
    p.telop("肩回し（ゆっくり）", s, p.t)

M10 = M + "10-breath-arms-v2-2/"  # v2-3: 深呼吸・腕上げ・仕上げ・冒頭/終わりの待機（PC書き出し）
M9 = M + "09-idle-bridge-v2-1/"  # v2-2: PCクリップに接する太もも待機（×3モデル、鏡映し済み）
XF_E = 1.0  # E（第1本目の深呼吸・腕上げ）との境目の溶かし

def bridge_idles(p):
    """E の待機が続く区間のうち 09 の runs.json と開始秒が一致するものを PC 書き出しの1本に置き換え、
    E との境目（深呼吸・腕上げの前後）は XF_E 秒の溶かしでなじませる"""
    runs = json.load(open(os.path.join(REPO, M9, "runs.json")))
    out, i, V = [], 0, p.video
    while i < len(V):
        v = V[i]
        if v["tag"] == "idle":
            j = i
            while j + 1 < len(V) and V[j + 1]["tag"] == "idle":
                j += 1
            r = next((r for r in runs if abs(r["start"] - v["start"]) < 0.01), None)
            if r:
                d = round(V[j]["start"] + V[j]["dur"] - v["start"], 3)
                assert abs(d - r["dur"]) < 0.01, (v["start"], d, r["dur"])
                out.append({"src": M9 + "idle-%07.2f-%05.2fs-1080p.mp4" % (r["start"], r["dur"]), "in": 0.0, "out": d,
                            "start": v["start"], "dur": d, "mirror": False, "tag": "idle-pc"})
                i = j + 1; continue
        out.append(v); i += 1
    # v2-3: 深呼吸・腕上げ（横）・仕上げ・冒頭/終わりの待機も PC 書き出し（10）に。これで E は使わない
    rep = {"breath": "breath-10s-1080p.mp4", "arms-side": "arms-side-6s-1080p.mp4", "breath-cool": "breath-cool-10s-1080p.mp4"}
    out2, i = [], 0
    while i < len(out):
        v = out[i]
        if v["src"] == E and v["tag"] in rep:
            d = v["dur"]
            out2.append({"src": M10 + rep[v["tag"]], "in": 0.0, "out": d, "start": v["start"], "dur": d, "mirror": False,
                         "tag": v["tag"] + "-pc"}); i += 1; continue
        if v["src"] == E and v["tag"] == "idle":
            j = i
            while j + 1 < len(out) and out[j + 1]["src"] == E and out[j + 1]["tag"] == "idle":
                j += 1
            d = round(out[j]["start"] + out[j]["dur"] - v["start"], 3)
            f = "idle-%07.2f-%05.2fs-1080p.mp4" % (v["start"], d)
            assert os.path.exists(os.path.join(REPO, M10, f)), f
            out2.append({"src": M10 + f, "in": 0.0, "out": d, "start": v["start"], "dur": d, "mirror": False, "tag": "idle-pc"})
            i = j + 1; continue
        out2.append(v); i += 1
    out = out2
    for a, b in zip(out, out[1:]):  # E と PC 待機の境目（v2-3 では該当なし）
        if (a["src"] == E) != (b["src"] == E) and "idle-pc" in (a["tag"], b["tag"]):
            last = a["in"] if a.get("freeze") else a["out"] - 2.0 / 30 * (a["out"] - a["in"]) / a["dur"]
            b["xfade_from"] = [a["src"], round(last, 4), a["mirror"]]; b["xf"] = XF_E
    p.video = out

if __name__ == "__main__":
    p = build()
    bridge_idles(p)
    # 字幕の重なり・音声の範囲を確認
    plan = {"total": round(p.t, 3), "video": p.video, "audio": p.audio, "subtitles": p.subs, "telops": p.telops,
            "notes": p.notes, "digits": p.digits, "windows": p.windows, "blocks": p.marks}
    os.makedirs(BUILD, exist_ok=True)
    json.dump(plan, open(os.path.join(BUILD, "plan-ep02.json"), "w"), ensure_ascii=False, indent=1)
    for m in p.marks:
        print(f"{m['start']:8.2f}  {m['block']}")
    print(f"total {p.t:.2f}s  video pieces {len(p.video)}  audio {len(p.audio)}  subs {len(p.subs)}  windows {len(p.windows)}")
    # 音声の重なりチェック（同時に2本鳴らない）
    ev = sorted((a["start"], a["start"] + ((a["src_out"] if a["src_out"] is not None else dur(a["label"]) if not a["label"].startswith("count-") else 0.4) - a["src_in"]), a["label"]) for a in p.audio)
    for (s1, e1, l1), (s2, e2, l2) in zip(ev, ev[1:]):
        if s2 < e1 - 0.05:
            print(f"OVERLAP {l1} {s1:.2f}-{e1:.2f} / {l2} {s2:.2f}")
