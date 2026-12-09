#!/usr/bin/env python3
"""ep01 v3 組み立て計画: assembly-cues.json（正本）から、604秒の
音声イベント・字幕イベント・カウント数字・筋肉パネル・拡大窓・テロップの時刻表を作る。

v2 build-plan.py からの主な変更:
- 全長 604.0 秒（18,120 フレーム）。区間開始は segment-starts.csv の v3 値。
- 時刻はすべて assembly-cues.json の onset / inhale / exhale / peak / lower から取る。
- 「吸ってー、吐いてー」「上げてー、下ろしてー」系のキュー声は、ファイル内の無音の切れ目で
  前半・後半に切り分け、前半を動き始め（吸気・上げ）、後半を下ろし始め（呼気・下げ）に合わせる。
  字幕も同じ切れ目で2つの表示単位に分ける（文言は不変。連結して元の文と一致することを assert）。
- カウント声（いち〜し）は回し系（首・肩・手首）のみ。カウント数字も声のカウント区間だけに出す。
- 首は新しい4行（*-v3.wav）。種目名「首の運動」、補足テロップを区間のあいだ出し続ける。
- 結びは文間0.3秒で576〜604秒に収める（早送りなし）。
出力: production/ep01-v3/build/plan-v3.json
"""
import json, os, re, importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # production/ep01-v3
REPO = os.path.dirname(os.path.dirname(HERE))
V2LINES = os.path.join(REPO, "production/ep01-v2/materials/voice-lines")
V3MAT = os.path.join(HERE, "materials")
CUES = os.path.join(REPO, "reports/ep01-v3-retiming/stage03-render/assembly-cues.json")
STARTS = os.path.join(REPO, "reports/ep01-v3-retiming/stage03-render/segment-starts.csv")
BUILD = os.path.join(HERE, "build")
COUNTS = os.path.join(BUILD, "count-beats")
MEAS = json.load(open(os.path.join(HERE, "scripts", "voice-measure.json")))
TOTAL = 604.0
PAUSE = 0.5

# v2 の台本文言をそのまま読み込む（1字も変えないため、コピーせず v2 のスクリプトから取る）
spec = importlib.util.spec_from_file_location("v2plan", os.path.join(REPO, "production/ep01-v2/materials/build-plan.py"))
v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)
TEXT = dict(v2.TEXT)
# 首の4行は v3 の新版（materials/README.md の表が正本。下で README と照合する）
NECK_V3 = {
 "s03-neck-01-v3": "首をゆっくり動かします。後ろには倒さずに、前だけで、小さく動かしましょう。",
 "s03-neck-02-v3": "右から、四回。",
 "s03-neck-03-v3": "反対、左から、四回。",
 "s03-neck-04-v3": "首が痛い方は、お休みして、肩の力を抜いておきましょう。",
}
readme = open(os.path.join(V3MAT, "README.md"), encoding="utf-8").read()
for k, t in NECK_V3.items():
    assert re.search(re.escape(k) + r"\.wav \| " + re.escape(t) + r" \|", readme), ("README mismatch", k)
for i in range(1, 5):
    del TEXT["s03-neck-%02d" % i]
TEXT.update(NECK_V3)

def path_of(label):
    return os.path.join(V3MAT if label.endswith("-v3") else V2LINES, label + ".wav")
def dur(label): return MEAS[label]["dur"]
def lead(label): return MEAS[label]["lead"]

# キュー声の切れ目（ファイル内秒）。無音の切れ目を 20ms/10ms RMS で実測（scripts/voice-measure.json と build-report §3）
SPLIT = {
 "s02-posture-05": 1.35, "s02-posture-06": 1.35, "s02-posture-07": 1.35,
 "s11-cooldown-03": 1.35, "s11-cooldown-04": 1.35,
 "s06-arms-03": 0.97, "s07-elbows-02": 0.96, "s09-knees-02": 0.77, "s09-knees-04": 0.77,
 "s10-heels-02": 0.97, "s08-ankles-02": 0.81, "s08-ankles-04": 0.81,
}
SPLIT_TEXT = {  # 前半・後半の表示単位（連結で元の文になる）
 "s02-posture-05": ["吸ってー、", "吐いてー。"], "s02-posture-06": ["吸ってー、", "吐いてー。"],
 "s02-posture-07": ["吸ってー、", "吐いてー。"], "s11-cooldown-03": ["吸ってー、", "吐いてー。"],
 "s11-cooldown-04": ["吸ってー、", "吐いてー。"],
 "s06-arms-03": ["上げてー、", "下ろしてー。"], "s07-elbows-02": ["曲げてー、", "伸ばしてー。"],
 "s09-knees-02": ["伸ばしてー、", "戻してー。"], "s09-knees-04": ["伸ばしてー、", "戻してー。"],
 "s10-heels-02": ["上げてー、", "下ろしてー。"],
 "s08-ankles-02": ["上げてー、", "下げてー。"], "s08-ankles-04": ["上げてー、", "下げてー。"],
}

def load_cues():
    cues = json.load(open(CUES))
    out = {}
    for c in cues:
        out.setdefault((c["segment"], c["group"]), []).append(c)
    for v in out.values():
        v.sort(key=lambda c: c["repetition"])
    return out

def build():
    C = load_cues()
    starts = {r.split(",")[0]: float(r.split(",")[2]) for r in open(STARTS).read().split("\n")[1:] if r}
    audio, subs, digits, notes = [], [], [], []

    def add_audio(label, t, src_in=0.0, src_out=None, tag=None):
        src_out = dur(label) if src_out is None else src_out
        audio.append({"file": path_of(label), "start": round(t, 3), "src_in": src_in,
                      "src_out": round(src_out, 3), "label": tag or label})
    def place(label, t, sub_end=None):
        """行全体を t から置く。字幕は置いた時刻から音声の終わりまで。"""
        add_audio(label, t)
        subs.append({"label": label, "units": [[TEXT[label], round(t, 3), round(sub_end or (t + dur(label)), 3)]]})
        return t + dur(label)
    def place_seq(t, labels, gap=PAUSE):
        for l in labels:
            t = place(l, t) + gap
        return t - gap
    def back_seq(end, labels, gap=PAUSE):
        t = end
        for l in reversed(labels):
            t -= dur(l)
            place(l, t)
            t -= gap
        return t + gap
    def place_audible(label, at, sub_end=None):
        """聞こえ始め（先頭無音の後）が at+0.03 になるように置く"""
        t = at - lead(label) + 0.03
        add_audio(label, t)
        subs.append({"label": label, "units": [[TEXT[label], round(at + 0.03, 3), round(sub_end or (t + dur(label)), 3)]]})
        return t
    def place_split(label, at1, at2, end1, end2, tag=None):
        """キュー声を切れ目で2つに分け、前半の聞こえ始めを at1、後半の聞こえ始めを at2 に合わせる。
        字幕は前半 at1〜end1、後半 at2〜end2。"""
        cut = SPLIT[label]
        segs = MEAS[label]["segments"]
        a1 = segs[0][0]
        later = [s for s, e in segs if s >= cut]
        a2 = min(later) if later else cut + 0.02  # 切れ目が無音で分かれない行（足首）は 10ms RMS の谷を切れ目とする
        t1 = at1 - a1 + 0.03
        t2 = at2 - (a2 - cut) + 0.03
        add_audio(label, t1, 0.0, cut, (tag or label) + "/1")
        add_audio(label, t2, cut, dur(label), (tag or label) + "/2")
        u1, u2 = SPLIT_TEXT[label]
        subs.append({"label": label, "units": [[u1, round(at1 + 0.03, 3), round(end1, 3)],
                                                [u2, round(at2 + 0.03, 3), round(end2, 3)]]})
    def counts(group, tagp, digits_end):
        """回し系のカウント: 声「いち〜し」を各回の開始に、数字を各回の開始〜次の開始（最後は digits_end）"""
        for i, c in enumerate(group):
            n = i + 1
            audio.append({"file": os.path.join(COUNTS, "count-%02d.wav" % n), "start": round(c["onset_global"], 3),
                          "src_in": 0.0, "src_out": None, "label": f"count-{tagp}{n}"})
            e = group[i + 1]["onset_global"] if i + 1 < len(group) else digits_end
            digits.append({"start": c["onset_global"], "end": round(e, 3), "text": str(n), "seg": tagp})

    # ---- intro 0-85 ----
    place_seq(0.3, ["s00-opening-%02d" % i for i in range(1, 9)])
    place_seq(47.0, ["s01-cautions-%02d" % i for i in range(1, 7)])

    # ---- 01_breath 85-136: 導入4行 → 吸ってー/吐いてー を吸気・呼気の開始へ ----
    br = C[("01_breath", 1)]
    place_seq(starts["01_breath"] + 0.3, ["s02-posture-01", "s02-posture-02", "s02-posture-03", "s02-posture-04"])
    for i, c in enumerate(br):
        lab = "s02-posture-%02d" % (5 + i)
        place_split(lab, c["inhale_global"], c["exhale_global"],
                    c["exhale_global"] - 0.1, c["onset_global"] + c["period"] - 0.1)
    b_end = br[-1]["onset_global"] + br[-1]["period"]
    place_seq(b_end + 0.2, ["s02-posture-08", "s02-posture-09"])

    # ---- 02_neck 136-194 ----
    n1, n2 = C[("02_neck", 1)], C[("02_neck", 2)]
    back_seq(n1[0]["onset_global"], ["s03-neck-01-v3", "s03-neck-02-v3"])
    g1_end = n1[-1]["onset_global"] + n1[-1]["period"]
    counts(n1, "neck-r", g1_end)
    place("s03-neck-03-v3", g1_end + 0.4)
    g2_end = n2[-1]["onset_global"] + n2[-1]["period"]
    counts(n2, "neck-l", g2_end)
    place("s03-neck-04-v3", g2_end + PAUSE)

    # ---- 03_shoulders 194-242 ----
    s1, s2 = C[("03_shoulders", 1)], C[("03_shoulders", 2)]
    back_seq(s1[0]["onset_global"], ["s04-shoulders-01", "s04-shoulders-02"])
    e1 = s1[-1]["onset_global"] + s1[-1]["period"]
    counts(s1, "shoulder-f", e1)
    place("s04-shoulders-03", e1 + 0.6)
    e2 = s2[-1]["onset_global"] + s2[-1]["period"]
    counts(s2, "shoulder-b", e2)
    place("s04-shoulders-04", e2 + PAUSE)

    # ---- 04_wrists_grip 242-298 ----
    w1, w2, gp = C[("04_wrists_grip", 1)], C[("04_wrists_grip", 2)], C[("04_wrists_grip", 3)]
    back_seq(w1[0]["onset_global"], ["s05-wrists-01", "s05-wrists-02"])
    e1 = w1[-1]["onset_global"] + w1[-1]["period"]
    counts(w1, "wrist-r", e1)
    place("s05-wrists-03", e1 + 0.2)
    e2 = w2[-1]["onset_global"] + w2[-1]["period"]
    counts(w2, "wrist-l", e2)
    place("s05-wrists-04", e2)
    # 「開いて、握って。開いて、握って。」（2回分）を1回目と3回目の開始に置く
    place_audible("s05-wrists-05", gp[0]["onset_global"], sub_end=gp[2]["onset_global"] - 0.05)
    place_audible("s05-wrists-05", gp[2]["onset_global"])

    # ---- 05_forward_raise 298-338 ----
    ar = C[("05_forward_raise", 1)]
    back_seq(ar[0]["onset_global"] - 0.2, ["s06-arms-01", "s06-arms-02"])
    for c in ar:
        place_split("s06-arms-03", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)
    place("s06-arms-04", ar[-1]["onset_global"] + ar[-1]["period"] + PAUSE)

    # ---- 06_elbows 338-373 ----
    el = C[("06_elbows", 1)]
    back_seq(el[0]["onset_global"] - 0.2, ["s07-elbows-01"])
    for c in el:
        place_split("s07-elbows-02", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)
    place("s07-elbows-03", el[-1]["onset_global"] + el[-1]["period"] + PAUSE)

    # ---- 07_ankle_pumps 373-431 ----
    a1, a2 = C[("07_ankle_pumps", 1)], C[("07_ankle_pumps", 2)]
    back_seq(a1[0]["onset_global"] - 0.2, ["s08-ankles-01"])
    for c in a1:
        place_split("s08-ankles-02", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)
    back_seq(a2[0]["onset_global"] - 0.3, ["s08-ankles-03"])
    for c in a2:
        place_split("s08-ankles-04", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)

    # ---- 08_knee_right 431-460 / 08_knee_left 460-491 ----
    kr, kl = C[("08_knee_right", 1)], C[("08_knee_left", 1)]
    back_seq(kr[0]["onset_global"] - 0.2, ["s09-knees-01"])
    for c in kr:
        place_split("s09-knees-02", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)
    place("s09-knees-03", starts["08_knee_left"] + 0.3)
    for c in kl:
        place_split("s09-knees-04", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)
    place("s09-knees-05", kl[-1]["onset_global"] + kl[-1]["period"] + PAUSE)

    # ---- 09_heel_march 491-539 ----
    he, ma = C[("09_heel_march", 1)], C[("09_heel_march", 2)]
    back_seq(he[0]["onset_global"] - 0.2, ["s10-heels-01"])
    for c in he:
        place_split("s10-heels-02", c["onset_global"], c["lower_global"],
                    c["lower_global"] - 0.05, c["onset_global"] + c["period"] - 0.15)
    # 「最後に、座ったまま足踏みをします。右、左、右、左。」: 末尾の「右、左、右、左」（ファイル内 3.36〜5.16秒）の
    # 中心を 1〜4歩目（527〜530秒、各1秒）の中心 528.5 秒に合わせる。
    heels03_words = (3.36 + 5.16) / 2
    st = (ma[0]["onset_global"] + ma[3]["onset_global"] + 1.0) / 2 - heels03_words
    place("s10-heels-03", st)
    # 「右、左、右、左。」の4語の立ち上がり（0.26/0.98/1.66/2.26秒）と 5〜8歩目（531〜534秒）のずれの平均が0になるよう置く
    h4 = [a for a, b in MEAS["s10-heels-04"]["segments"]]
    steps = [c["onset_global"] for c in ma[4:8]]
    assert len(h4) == 4
    place("s10-heels-04", sum(st_ - w for st_, w in zip(steps, h4)) / 4)
    place("s10-heels-05", ma[-1]["onset_global"] + 1.0 + PAUSE)
    notes.append(f"足踏み: 「右、左、右、左」は語の間隔（約0.67秒）が歩幅（1秒）より短いので、4語のまとまりの中心を4歩の中心に合わせた。")

    # ---- 10_cooldown 539-576 ----
    cd = C[("10_cooldown", 1)]
    # 仕上げの1行は末尾の「吸ってー」（ファイル内 4.98秒〜）を1回目の吸気 545 に合わせる
    sut = MEAS["s11-cooldown-01"]["segments"]
    suu = [s for s, e in sut if s >= 4.9][0]
    t = cd[0]["inhale_global"] - suu + 0.03
    place("s11-cooldown-01", t)
    place_audible("s11-cooldown-02", cd[0]["exhale_global"], sub_end=cd[0]["onset_global"] + cd[0]["period"] - 0.1)
    for i, c in enumerate(cd[1:]):
        place_split("s11-cooldown-%02d" % (3 + i), c["inhale_global"], c["exhale_global"],
                    c["exhale_global"] - 0.1, c["onset_global"] + c["period"] - 0.1)
    place("s11-cooldown-05", cd[-1]["onset_global"] + cd[-1]["period"] + PAUSE)

    # ---- closing 576-604: 文間0.3秒、早送りなし ----
    end = place_seq(starts["closing"], ["s12-closing-%02d" % i for i in range(1, 6)], gap=0.3)
    notes.append(f"結び: 5行を文間0.3秒で {starts['closing']:.2f}〜{end:.2f} 秒に配置（枠 576〜604）。")

    # ---- テロップ（種目名・注意喚起・首の補足・「節」） ----
    names = [("01_breath", "深呼吸"), ("02_neck", "首の運動"), ("03_shoulders", "肩回し"),
             ("04_wrists_grip", "手首回し・グーパー"), ("05_forward_raise", "腕上げ（前）"),
             ("06_elbows", "肘の曲げ伸ばし"), ("07_ankle_pumps", "足首パンプ"),
             ("08_knee_right", "膝の伸ばし"), ("09_heel_march", "かかと上げ・足踏み"),
             ("10_cooldown", "クールダウン")]
    telops = []
    for seg, name in names:
        s = starts[seg]
        telops.append({"style": "ExerciseName", "start": s, "end": s + max(3.0, len(name) / 4.0), "text": name})
    telops.append({"style": "NeckNote", "start": starts["02_neck"], "end": starts["03_shoulders"] - 0.6,
                   "text": "後ろには倒さないでね。前だけで、小さく"})

    # ---- 筋肉パネル（足首以降）: 予告1.5秒＋反復ごとに頭出し ----
    panels = []
    def pgroup(clip, grp, flipped=False):
        panels.append({"clip": clip, "flipped": flipped, "preview": 1.5,
                       "onsets": [c["onset_global"] for c in grp], "period": grp[0]["period"],
                       "peak_offset": grp[0]["peak_global"] - grp[0]["onset_global"],
                       "lower_offset": grp[0]["lower_global"] - grp[0]["onset_global"]})
    pgroup("ankle-front", a1); pgroup("heel", a2)
    pgroup("knee", kr); pgroup("knee", kl, flipped=True)
    pgroup("heel", he)

    # ---- 拡大窓（首・肩・手首）: 説明中の予告1周＋2組目の最初の1回（本編と同期） ----
    zm = json.load(open(os.path.join(REPO, "reports/ep01-v3-zoom-windows/assembly-manifest.json")))
    windows = []
    for src in zm["sources"]:
        scene = src["scene"]; z = src["local_zero_in_main_seconds"]
        g1, g2 = src["groups"]
        pv = src["preview_before_count"]
        pdur = pv["duration_after_retiming_seconds"]
        # 予告: 最初の1回の0.2秒前に消し終える（1周＝pdur 秒を丸ごと見せる）
        w_end = g1["global_start_seconds"] - 0.2
        w_start = max(z + 0.3, w_end - pdur)
        windows.append({"scene": scene, "kind": "preview", "start": round(w_start, 3), "end": round(w_end, 3),
                        "src_local": pv["source_local_start_seconds"], "speed": pv["playback_speed"],
                        "src_dur": pv["source_duration_seconds"], "group": 1,
                        "crop": src["recommended_crop"], "clean": src["clean"]})
        # 2組目: 最初の1回だけ本編と同期（0.3秒前にフェードインし、2回目の頭で消し終える）
        s2 = g2["global_start_seconds"]
        windows.append({"scene": scene, "kind": "sync", "start": round(s2 - 0.3, 3), "end": round(s2 + g2["period_seconds"], 3),
                        "src_local": round(s2 - 0.3 - z, 3), "speed": 1.0, "src_dur": round(g2["period_seconds"] + 0.3, 3),
                        "group": 2, "crop": src["recommended_crop"], "clean": src["clean"]})

    audio.sort(key=lambda e: e["start"]); subs.sort(key=lambda e: e["units"][0][1]); digits.sort(key=lambda e: e["start"])
    return {"total": TOTAL, "audio": audio, "subtitles": subs, "digits": digits, "telops": telops,
            "panels": panels, "windows": windows, "notes": notes}

def check(plan):
    problems = []
    # 文言 assert: 字幕の表示単位を連結すると台本の文と一致
    used = set()
    for s in plan["subtitles"]:
        joined = "".join(u[0] for u in s["units"])
        assert joined == TEXT[s["label"]], (s["label"], joined)
        used.add(s["label"])
    missing = set(TEXT) - used
    assert not missing, ("lines not placed", sorted(missing))
    # v2 の文言と比べ、首の4行以外は1字も変わっていないこと
    for k, t in v2.TEXT.items():
        if not k.startswith("s03-neck"):
            assert TEXT[k] == t, k
    # 聞こえる区間の重なり（同じファイルの前半/後半どうしも含む）
    evs = []
    for e in plan["audio"]:
        lab = os.path.basename(e["file"])[:-4]
        if lab in MEAS:
            sg = [(a, b) for a, b in MEAS[lab]["segments"] if a >= e["src_in"] - 1e-6 and b <= (e["src_out"] or 99) + 1e-6]
            if not sg: continue
            evs.append((e["start"] + sg[0][0] - e["src_in"], e["start"] + sg[-1][1] - e["src_in"], e["label"]))
        else:
            evs.append((e["start"], e["start"] + 0.45, e["label"]))
    evs.sort()
    for (s1, e1, l1), (s2, e2, l2) in zip(evs, evs[1:]):
        if e1 > s2 + 0.01:
            problems.append(f"OVERLAP {l1} ends {e1:.2f} > {l2} starts {s2:.2f}")
    for s, e, l in evs:
        if e > TOTAL or s < 0:
            problems.append(f"OUT OF RANGE {l} {s:.2f}-{e:.2f}")
    # 字幕の重なり
    units = sorted((u[1], u[2], s["label"]) for s in plan["subtitles"] for u in s["units"])
    for (a1, b1, l1), (a2, b2, l2) in zip(units, units[1:]):
        if b1 > a2 + 0.01:
            problems.append(f"SUB OVERLAP {l1} {b1:.2f} > {l2} {a2:.2f}")
    return problems, evs

if __name__ == "__main__":
    plan = build()
    probs, evs = check(plan)
    os.makedirs(BUILD, exist_ok=True)
    json.dump(plan, open(os.path.join(BUILD, "plan-v3.json"), "w"), ensure_ascii=False, indent=1)
    print(f"audio {len(plan['audio'])}, subtitle lines {len(plan['subtitles'])}, digits {len(plan['digits'])}, "
          f"panels {len(plan['panels'])}, windows {len(plan['windows'])}")
    print("text assert: OK (all lines placed, joined units == script text, non-neck lines identical to v2)")
    print("\n".join(probs) if probs else "no audible overlaps / overflow, no subtitle overlaps")
    for w in plan["windows"]:
        print("window", w["scene"], w["kind"], w["start"], w["end"])
    for n in plan["notes"]:
        print("NOTE", n)
