#!/usr/bin/env python3
"""ep01 組み立て: 音声・字幕・パネルのタイムライン計画を生成する。
入力: assembly-sync.json（動作開始フレーム解析結果）
出力: assembly-plan.json（音声イベント・字幕イベント・パネル出現・カウント数字）

配置の原則（2026-12-08 夜、解析結果を受けて確定）:
- キュー/カウントは動作開始フレームに頭合わせ。ただしキュー音声ファイルの先頭無音
  （LEAD）を差し引いて配置し、聞こえ始めが動作開始+0.03秒になるようにする。
- 導入セリフは、初回動作の開始に終わるよう遡って配置する（前セグメントの無音テールへの
  はみ出しは許容）。逐次配置だと導入が初回動作に間に合わないため。
- Seg2 は例外: 導入4行（19.9秒）に対し初回呼吸が96.43秒と早く、遡っても収まらない
  ため、EDL §2 の逐次配置を優先し、キューは遅れて配置する（既知の問題として記録）。
- Seg5 のグーパー導入行と Seg8 の区切り行は、モーションの切替間隔が短いため配置を調整
  （グーパー音声は3回目から、足首のつま先キュー8回目は省略）。詳細は notes を参照。
"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINES = os.path.join(BASE, "assets", "voice-test", "ep01-lines")
BEATS = os.path.join(BASE, "assets", "voice-test", "count-beats")

DUR = {
 "s00-opening-01":3.52,"s00-opening-02":4.64,"s00-opening-03":1.92,"s00-opening-04":5.92,
 "s00-opening-05":5.76,"s00-opening-06":7.68,"s00-opening-07":5.12,"s00-opening-08":7.04,
 "s01-cautions-01":3.04,"s01-cautions-02":5.76,"s01-cautions-03":4.64,"s01-cautions-04":6.88,
 "s01-cautions-05":7.04,"s01-cautions-06":5.60,
 "s02-posture-01":4.16,"s02-posture-02":4.80,"s02-posture-03":3.52,"s02-posture-04":5.92,
 "s02-posture-05":2.40,"s02-posture-06":2.40,"s02-posture-07":2.40,"s02-posture-08":0.80,
 "s02-posture-09":2.24,
 "s03-neck-01":5.60,"s03-neck-02":2.24,"s03-neck-03":2.72,"s03-neck-04":5.60,
 "s04-shoulders-01":6.08,"s04-shoulders-02":1.92,"s04-shoulders-03":1.92,"s04-shoulders-04":1.92,
 "s05-wrists-01":3.52,"s05-wrists-02":2.24,"s05-wrists-03":2.08,"s05-wrists-04":4.48,
 "s05-wrists-05":4.16,
 "s06-arms-01":4.00,"s06-arms-02":3.36,"s06-arms-03":1.76,"s06-arms-04":5.28,
 "s07-elbows-01":5.44,"s07-elbows-02":1.92,"s07-elbows-03":2.88,
 "s08-ankles-01":5.12,"s08-ankles-02":1.60,"s08-ankles-03":5.12,"s08-ankles-04":1.60,
 "s09-knees-01":6.40,"s09-knees-02":1.60,"s09-knees-03":1.76,"s09-knees-04":1.60,
 "s09-knees-05":4.16,
 "s10-heels-01":5.28,"s10-heels-02":1.76,"s10-heels-03":5.44,"s10-heels-04":2.88,
 "s10-heels-05":1.60,
 "s11-cooldown-01":5.76,"s11-cooldown-02":1.76,"s11-cooldown-03":2.40,"s11-cooldown-04":2.40,
 "s11-cooldown-05":4.64,
 "s12-closing-01":2.56,"s12-closing-02":3.68,"s12-closing-03":7.68,"s12-closing-04":8.00,
 "s12-closing-05":4.80,
}
# キュー音声の先頭無音＝発話開始までの時間。20ms窓RMS > -35dB で実測。
# 注意: silencedetect の先頭 silence_end は、発話がほぼ即始まるファイルでは
# ファイル途中のポーズの終わりを指すため誤り（s09-knees-02 は 0.439 と出たが
# 実測 0.06、s11-cooldown-02 は 0.797 と出たが実測 0.06）。
LEAD = {
 "s02-posture-05":0.52,"s02-posture-06":0.52,"s02-posture-07":0.52,
 "s03-neck-02":0.28,"s04-shoulders-02":0.24,"s05-wrists-02":0.28,
 "s05-wrists-05":0.34,"s06-arms-03":0.34,"s07-elbows-02":0.30,
 "s08-ankles-02":0.34,"s08-ankles-04":0.34,"s09-knees-02":0.06,"s09-knees-04":0.06,
 "s10-heels-02":0.34,"s10-heels-04":0.26,"s11-cooldown-02":0.06,
 "s11-cooldown-03":0.52,"s11-cooldown-04":0.52,
}
TEXT = {
 "s00-opening-01":"おはようございます。セッちゃんのイス体操です。",
 "s00-opening-02":"今日は、座ったまま全身10分。私と一緒に動きましょう。",
 "s00-opening-03":"はじめまして、節子です。",
 "s00-opening-04":"節子の「せつ」は、節々の「ふし」と同じ字です。セッちゃんと呼んでくださいね。",
 "s00-opening-05":"節々の友だちで、「ふし友」。みなさんのことを、そう呼ばせてくださいね。",
 "s00-opening-06":"私は74歳。一人だと、体操もつい後回し。だから、ご一緒できるとうれしいです。",
 "s00-opening-07":"私の体は、朝はまだ寝ぼけています。ゆっくり起こしましょう。",
 "s00-opening-08":"難しいことはしません。無理せんでええよ、できた分だけ。それが、この体操の合言葉です。",
 "s01-cautions-01":"始める前に、三つだけお約束です。",
 "s01-cautions-02":"一つ目。痛みがあるところは動かしません。痛い動きは、今日はお休みです。",
 "s01-cautions-03":"二つ目。気分が悪くなったら、すぐにやめて休んでください。",
 "s01-cautions-04":"三つ目。ご病気の治療中の方は、かかりつけのお医者さんに相談してからにしてください。",
 "s01-cautions-05":"イスは、ぐらぐらしない、しっかりしたイスを使ってください。足の裏が床につく高さが目安です。",
 "s01-cautions-06":"お水も近くに置いてくださいね。のどが渇く前に、少しずつ飲みましょう。",
 "s02-posture-01":"では、イスに浅く座って、背筋をすっと伸ばしましょう。",
 "s02-posture-02":"足は肩幅くらいに開いて、足の裏を床にぺったりつけます。",
 "s02-posture-03":"両手は太ももの上に、楽に置いてください。",
 "s02-posture-04":"まず、深呼吸を三回します。鼻からゆっくり吸って、口からゆっくり吐きます。",
 "s02-posture-05":"吸ってー、吐いてー。",
 "s02-posture-06":"吸ってー、吐いてー。",
 "s02-posture-07":"吸ってー、吐いてー。",
 "s02-posture-08":"はい。",
 "s02-posture-09":"ひと息つくのは、得意なんです。",
 "s03-neck-01":"首をゆっくり回します。大きくなくて大丈夫、小さな円で回しましょう。",
 "s03-neck-02":"右回りに、四回。",
 "s03-neck-03":"反対、左回りに、四回。",
 "s03-neck-04":"首が痛い方は、回さずに、左右にゆっくり倒すだけでも大丈夫です。",
 "s04-shoulders-01":"次は肩です。両手を肩にのせて、肘で大きな円を描くように回します。",
 "s04-shoulders-02":"前に四回。",
 "s04-shoulders-03":"後ろに四回。",
 "s04-shoulders-04":"はい、肩はここまでです。",
 "s05-wrists-01":"手を前に出して、手首をぐるぐる回します。",
 "s05-wrists-02":"右回りに四回。",
 "s05-wrists-03":"左回りに四回。",
 "s05-wrists-04":"指も、グーパーします。大きく開いて、ぎゅっと握って。",
 "s05-wrists-05":"開いて、握って。開いて、握って。",
 "s06-arms-01":"腕を前に上げます。肩の高さまでで十分です。",
 "s06-arms-02":"息を吐きながら上げて、吸いながら下ろします。",
 "s06-arms-03":"上げてー、下ろしてー。",
 "s06-arms-04":"肩が痛い方は、上がるところまでで止めてください。無理せんでええよ。",
 "s07-elbows-01":"肘を曲げて、手を肩に近づけます。次に、前にすっと伸ばします。",
 "s07-elbows-02":"曲げてー、伸ばしてー。",
 "s07-elbows-03":"指先まで、気持ちよく伸ばしましょう。",
 "s08-ankles-01":"ここからは足です。かかとを床につけたまま、つま先を上げ下げします。",
 "s08-ankles-02":"上げてー、下げてー。",
 "s08-ankles-03":"次は反対に、つま先を床につけて、かかとを上げ下げします。",
 "s08-ankles-04":"上げてー、下げてー。",
 "s09-knees-01":"右足の膝を伸ばして、足を前に上げます。太ももに力が入るのを感じてください。",
 "s09-knees-02":"伸ばしてー、戻してー。",
 "s09-knees-03":"左足も同じです。",
 "s09-knees-04":"伸ばしてー、戻してー。",
 "s09-knees-05":"膝の裏が痛い方は、伸ばし切らなくて大丈夫です。",
 "s10-heels-01":"両足のかかとを、ゆっくり上げます。イスの座面を持っても大丈夫です。",
 "s10-heels-02":"上げてー、下ろしてー。",
 "s10-heels-03":"最後に、座ったまま足踏みをします。右、左、右、左。",
 "s10-heels-04":"右、左、右、左。",
 "s10-heels-05":"はい、よく動きました。",
 "s11-cooldown-01":"仕上げに、深呼吸を三回します。両手を大きく回しながら、吸ってー。",
 "s11-cooldown-02":"吐いてー、手を下ろします。",
 "s11-cooldown-03":"吸ってー、吐いてー。",
 "s11-cooldown-04":"吸ってー、吐いてー。",
 "s11-cooldown-05":"両手を太ももに戻して、目を閉じて、少し休みましょう。",
 "s12-closing-01":"今日の体操は、これでおしまいです。",
 "s12-closing-02":"今日も、できたね。ご一緒できて、うれしかったです。",
 "s12-closing-03":"ふし友のみなさん、よかったら、コメントに「やったよ」と教えてください。一言だけでも、うれしいです。",
 "s12-closing-04":"次回は、肩と首をゆっくり動かす10分です。月・水・金の朝7時、いつもの時間に会いましょう。",
 "s12-closing-05":"それでは、セッちゃんでした。今日も一日、元気でね。",
}
COUNT_FILES = {1:"count-01-ichi.wav",2:"count-02-ni.wav",3:"count-03-san.wav",
               4:"count-04-shi.wav",5:"count-05-go.wav",6:"count-06-roku.wav",
               7:"count-07-nana.wav",8:"count-08-hachi.wav",9:"count-09-kyu.wav",
               10:"count-10-ju.wav"}
PAUSE = 0.5

def median(xs):
    s = sorted(xs)
    return s[len(s)//2]

def build(sync):
    audio, subs, panels, digits, notes = [], [], [], [], []
    seg = sync["segments"]
    def onsets(key, direction=None):
        cyc = seg[key]["cycles"]
        if direction:
            cyc = [c for c in cyc if c.get("direction") == direction]
        return [c["onset_sec"] for c in cyc]
    def split4(key):
        """8周期を前半4・後半4に分ける"""
        cyc = [c["onset_sec"] for c in seg[key]["cycles"]]
        return cyc[:4], cyc[4:]
    def sub(file, start, end=None):
        subs.append({"start": round(start, 3), "end": round(end if end else start + DUR[file], 3),
                     "text": TEXT[file], "style": "Subtitle", "label": file})
    def place(file, start, sub_start=None):
        audio.append({"file": os.path.join(LINES, file + ".wav"), "start": round(start, 3),
                      "dur": DUR[file], "label": file})
        sub(file, sub_start if sub_start is not None else start)
    def place_cue(file, onset):
        """キューを動作開始に頭合わせ（先頭無音を差し引く）。字幕は聞こえ始めから。"""
        start = onset - LEAD.get(file, 0.0) + 0.03
        place(file, start, sub_start=onset + 0.03)
        return start
    def place_seq(start, files):
        t = start
        for f in files:
            place(f, t)
            t += DUR[f] + PAUSE
        return t - PAUSE
    def back_seq(end, files):
        """files（順序どおり）を end に終わるよう遡って配置。開始時刻を返す"""
        t = end
        for f in reversed(files):
            t -= DUR[f]
            place(f, t)
            t -= PAUSE
        return t + PAUSE
    def panel_appearances(clip, onset_list, flipped=False, preview=True):
        periods = [b - a for a, b in zip(onset_list, onset_list[1:])]
        med = median(periods) if periods else 3.0
        for i, o in enumerate(onset_list):
            per = periods[i] if i < len(periods) else med
            panels.append({"clip": clip, "onset": round(o, 3), "period": round(per, 3),
                           "preview": 1.5 if (preview and i == 0) else 0.0,
                           "flipped": flipped})

    # ---- Seg1 intro 0-90 ----
    place_seq(0.3, ["s00-opening-%02d" % i for i in range(1, 9)])
    place_seq(50.0, ["s01-cautions-%02d" % i for i in range(1, 7)])

    # ---- Seg2 breath 90-130: 逐次配置（既知の問題。notes参照） ----
    place_seq(90.3, ["s02-posture-01", "s02-posture-02", "s02-posture-03", "s02-posture-04",
                     "s02-posture-05", "s02-posture-06", "s02-posture-07",
                     "s02-posture-08", "s02-posture-09"])
    br = onsets("seg02_breath")
    for i, o in enumerate(br):
        digits.append({"start": o, "end": (br[i+1] if i + 1 < len(br) else 130.0), "text": str(i + 1)})
    notes.append("Seg2: 導入4行19.9秒に対し初回呼吸が96.43秒と早く、キューを動作開始に合わせると"
                 "音声が重なるため逐次配置を優先。キュー05/06/07は110.70/113.60/116.50に配置され、"
                 "モーションの呼吸（96.43/104.17/112.17）から最大14秒遅れる。根本解決にはモーション側の"
                 "再タイミングが必要。数字はモーションの呼吸に合わせた。")

    # ---- Seg3 neck 130-170: 導入を遡って配置 ----
    nr, nl = split4("seg03_neck")
    back_seq(nr[0], ["s03-neck-01", "s03-neck-02"])
    for i, o in enumerate(nr):
        audio.append({"file": os.path.join(BEATS, COUNT_FILES[i + 1]), "start": round(o, 3),
                      "dur": 0.6, "label": f"count-neck-r{i+1}"})
        digits.append({"start": o, "end": (nr[i+1] if i + 1 < len(nr) else nl[0]), "text": str(i + 1)})
    place("s03-neck-03", nr[-1] + (nl[0] - nr[-1]) / 2)
    for i, o in enumerate(nl):
        audio.append({"file": os.path.join(BEATS, COUNT_FILES[i + 1]), "start": round(o, 3),
                      "dur": 0.6, "label": f"count-neck-l{i+1}"})
        digits.append({"start": o, "end": (nl[i+1] if i + 1 < len(nl) else nl[-1] + 2.5), "text": str(i + 1)})
    place("s03-neck-04", nl[-1] + 2.5 + PAUSE)

    # ---- Seg4 shoulders 170-210: 導入を遡って配置 ----
    sf, sb = split4("seg04_shoulder")
    back_seq(sf[0], ["s04-shoulders-01", "s04-shoulders-02"])
    for i, o in enumerate(sf):
        audio.append({"file": os.path.join(BEATS, COUNT_FILES[i + 1]), "start": round(o, 3),
                      "dur": 0.6, "label": f"count-shoulder-f{i+1}"})
        digits.append({"start": o, "end": (sf[i+1] if i + 1 < len(sf) else sb[0]), "text": str(i + 1)})
    place("s04-shoulders-03", sf[-1] + (sb[0] - sf[-1]) / 2)
    for i, o in enumerate(sb):
        audio.append({"file": os.path.join(BEATS, COUNT_FILES[i + 1]), "start": round(o, 3),
                      "dur": 0.6, "label": f"count-shoulder-b{i+1}"})
        digits.append({"start": o, "end": (sb[i+1] if i + 1 < len(sb) else sb[-1] + 2.5), "text": str(i + 1)})
    place("s04-shoulders-04", sb[-1] + 2.5 + PAUSE)

    # ---- Seg5 wrists 210-250 ----
    wr = onsets("seg05_wrist", "right"); wl = onsets("seg05_wrist", "left"); gr = [c["onset_sec"] for c in seg["seg05_wrist"]["cycles"][8:]]
    back_seq(wr[0], ["s05-wrists-01", "s05-wrists-02"])
    for i, o in enumerate(wr):
        audio.append({"file": os.path.join(BEATS, COUNT_FILES[i + 1]), "start": round(o, 3),
                      "dur": 0.6, "label": f"count-wrist-r{i+1}"})
        digits.append({"start": o, "end": (wr[i+1] if i + 1 < len(wr) else wl[0]), "text": str(i + 1)})
    place("s05-wrists-03", wr[-1] + (wl[0] - wr[-1]) / 2)
    for i, o in enumerate(wl):
        audio.append({"file": os.path.join(BEATS, COUNT_FILES[i + 1]), "start": round(o, 3),
                      "dur": 0.6, "label": f"count-wrist-l{i+1}"})
        digits.append({"start": o, "end": (wl[i+1] if i + 1 < len(wl) else wl[-1] + 2.5), "text": str(i + 1)})
    # L4-04 は左回し終了（234.80）の直後に置き、グーパー音声は3回目の開始（239.60）に1回だけ置く。
    # 1〜2回目は導入行の発話中にセッちゃんが握る形になる（モーションの切替間隔0.8秒に4.48秒の行が入らないため）。
    place("s05-wrists-04", wl[-1] + 2.0 + 0.3)
    place_cue("s05-wrists-05", gr[2])
    for i, o in enumerate(gr):
        digits.append({"start": o, "end": (gr[i+1] if i + 1 < len(gr) else gr[-1] + 2.0), "text": str(i + 1)})
    notes.append("Seg5: 左回し終了234.80→グーパー開始235.60の間隔0.8秒に導入行4.48秒が入らないため、"
                 "グーパー音声は3回目の開始239.60に1回だけ配置（ファイル内の2回分で3〜4回目をカバー）。"
                 "1〜2回目は導入行の発話中に無音で握る。数字は4回すべて表示。")

    # ---- Seg6 arms 250-300: 導入を遡って配置 ----
    ar = onsets("seg06_arm_raise")
    back_seq(ar[0], ["s06-arms-01", "s06-arms-02"])
    for i, o in enumerate(ar):
        place_cue("s06-arms-03", o)
        digits.append({"start": o, "end": (ar[i+1] if i + 1 < len(ar) else ar[-1] + 2.5), "text": str(i + 1)})
    place("s06-arms-04", ar[-1] + 2.5 + PAUSE)

    # ---- Seg7 elbows 300-350 ----
    place("s07-elbows-01", 300.3)
    el = onsets("seg07_elbow")
    for i, o in enumerate(el):
        place_cue("s07-elbows-02", o)
        digits.append({"start": o, "end": (el[i+1] if i + 1 < len(el) else el[-1] + 2.5), "text": str(i + 1)})
    place("s07-elbows-03", el[-1] + 2.5 + PAUSE)

    # ---- Seg8 ankles 350-410 ----
    place_seq(350.3, ["s08-ankles-01"])
    an_f = onsets("seg08_ankle_toe"); an_b = onsets("seg08_ankle_heel")
    # つま先キューは1〜7回目のみ。8回目（370.03）は区切り行（369.93開始）と重なるため省略し、
    # 8回目は数字のみ表示する。区切り行はつま先7回目終了直後に置き、かかと開始375.53に終わる。
    for i, o in enumerate(an_f[:7]):
        place_cue("s08-ankles-02", o)
        digits.append({"start": o, "end": (an_f[i+1] if i + 1 < len(an_f) else an_b[0]), "text": str(i + 1)})
    digits.append({"start": an_f[7], "end": an_b[0], "text": "8"})
    panel_appearances("ankle-front", an_f)
    place("s08-ankles-03", an_f[6] + DUR["s08-ankles-02"] + 0.3)
    for i, o in enumerate(an_b):
        place_cue("s08-ankles-04", o)
        digits.append({"start": o, "end": (an_b[i+1] if i + 1 < len(an_b) else an_b[-1] + 3.0), "text": str(i + 1)})
    panel_appearances("heel", an_b)
    notes.append("Seg8: つま先8回目（370.03）は区切り行と重なるためキュー音声を省略（数字8は表示）。"
                 "区切り行は369.93-375.05で、かかと開始375.53に終わる。")

    # ---- Seg9 right knee 410-440: 導入を遡って配置 ----
    kr = onsets("seg09_knee_right")
    back_seq(kr[0], ["s09-knees-01"])
    for i, o in enumerate(kr):
        place_cue("s09-knees-02", o)
        digits.append({"start": o, "end": (kr[i+1] if i + 1 < len(kr) else 440.0), "text": str(i + 1)})
    panel_appearances("knee", kr, flipped=False)

    # ---- Seg10 left knee 440-470 ----
    place("s09-knees-03", 440.3)
    kl = onsets("seg10_knee_left")
    for i, o in enumerate(kl):
        place_cue("s09-knees-04", o)
        digits.append({"start": o, "end": (kl[i+1] if i + 1 < len(kl) else 470.0), "text": str(i + 1)})
    panel_appearances("knee", kl, flipped=True)
    place("s09-knees-05", kl[-1] + 2.5 + PAUSE)

    # ---- Seg11 heel+march 470-520 ----
    place_seq(470.3, ["s10-heels-01"])
    he = onsets("seg11_heel_raise"); ma = onsets("seg11_stepping")
    for i, o in enumerate(he):
        place_cue("s10-heels-02", o)
        digits.append({"start": o, "end": (he[i+1] if i + 1 < len(he) else ma[0]), "text": str(i + 1)})
    panel_appearances("heel", he)
    # L9-03 は「右、左、右、左」の語がファイル内3.35〜5.19秒にあるため、495.40に置いて
    # 1〜4歩目（498〜501秒）に重ねる（語の間隔0.5秒に対し歩幅1秒のため、最大0.76秒のずれが残る）。
    place("s10-heels-03", 495.40)
    place_cue("s10-heels-04", ma[4])
    for i, o in enumerate(ma):
        digits.append({"start": o, "end": (ma[i+1] if i + 1 < len(ma) else ma[-1] + 1.0), "text": str(i + 1)})
    place("s10-heels-05", ma[-1] + 1.0 + PAUSE)
    notes.append("Seg11: 足踏みの歩は画面左足（=セッちゃんの右足）から始まるため、セリフの「右、左」と一致する。"
                 "L9-03の歩数語は歩幅（1秒）より速い間隔（約0.5秒）で並ぶため、中央合わせで最大0.76秒のずれが残る。")

    # ---- Seg12 cooldown 520-560 ----
    place("s11-cooldown-01", 520.3)
    cd = onsets("seg12_cooldown_breath")
    period_cd = (cd[1] - cd[0]) if len(cd) > 1 else 6.0
    place_cue("s11-cooldown-02", cd[0] + period_cd / 2)
    place_cue("s11-cooldown-03", cd[1])
    place_cue("s11-cooldown-04", cd[2])
    for i, o in enumerate(cd):
        digits.append({"start": o, "end": (cd[i+1] if i + 1 < len(cd) else 560.0), "text": str(i + 1)})
    place("s11-cooldown-05", cd[2] + period_cd + PAUSE)

    # ---- Seg13 closing 560-600 ----
    place_seq(560.3, ["s12-closing-%02d" % i for i in range(1, 6)])

    audio.sort(key=lambda e: e["start"])
    subs.sort(key=lambda e: e["start"])
    digits.sort(key=lambda e: e["start"])
    panels.sort(key=lambda e: e["onset"])
    return {"audio": audio, "subtitles": subs, "panels": panels, "digits": digits, "notes": notes}

if __name__ == "__main__":
    with open(os.path.join(BASE, "assembly-sync.json")) as f:
        sync = json.load(f)
    plan = build(sync)
    out = os.path.join(BASE, "assembly-plan.json")
    with open(out, "w") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    # 重なりチェック（聞こえ始めベース: 配置時刻＋LEAD）
    problems = []
    evs = []
    for e in plan["audio"]:
        lead = LEAD.get(os.path.basename(e["file"])[:-4], 0.0)
        evs.append((e["start"] + lead, e["start"] + e["dur"] - 0.15, e["label"]))
    evs.sort()
    for (s1, e1, l1), (s2, e2, l2) in zip(evs, evs[1:]):
        if e1 > s2 + 0.01:
            problems.append(f"OVERLAP: {l1} audible ends {e1:.2f} > {l2} starts {s2:.2f}")
    for e in plan["audio"]:
        if e["start"] + e["dur"] > 600.5:
            problems.append(f"OVERFLOW: {e['label']} ends {e['start']+e['dur']:.2f}")
    print(f"audio events: {len(plan['audio'])}, subtitles: {len(plan['subtitles'])}, "
          f"panels: {len(plan['panels'])}, digits: {len(plan['digits'])}")
    print("PROBLEMS:" if problems else "no overlaps/overflow")
    for p in problems:
        print(" ", p)
    seg_bounds = [(0,90),(90,130),(130,170),(170,210),(210,250),(250,300),(300,350),(350,410),
                  (410,440),(440,470),(470,520),(520,560),(560,600)]
    for i,(s,e) in enumerate(seg_bounds):
        last = [a for a in plan["audio"] if s <= a["start"] < e]
        if last:
            le = max(a["start"] + a["dur"] for a in last)
            print(f"seg{i+1:02d} {s}-{e}: last audio ends {le:.2f} (tail {e-le:.2f}s)")
    for n in plan["notes"]:
        print("NOTE:", n)
