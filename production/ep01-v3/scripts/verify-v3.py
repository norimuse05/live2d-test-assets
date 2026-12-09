#!/usr/bin/env python3
"""完成 MP4 の検証: 形式・長さ・全フレームデコード、ラウドネス、声と動きの同期（音声の立ち上がり実測）、代表フレーム。
結果を build/verify-<版>.json と verify-<版>/*.png に書く（版はファイル名の ep01-assembled- の後ろ）。"""
import json, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
MP4 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ep01-assembled-v3-2.mp4")
TAG = os.path.basename(MP4)[len("ep01-assembled-"):-4]
VD = os.path.join(HERE, "verify-" + TAG); os.makedirs(VD, exist_ok=True)
res = {}
def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)
p = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate:format=duration",
        "-of", "json", MP4]); res["probe"] = json.loads(p.stdout)
d = sh(["ffmpeg", "-v", "error", "-i", MP4, "-map", "0:v", "-f", "null", "-"])
c = sh(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", MP4])
res["decode_errors"] = d.stderr.strip()[:2000]; res["decoded_frames"] = int(c.stdout.strip())
e = sh(["ffmpeg", "-nostats", "-i", MP4, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
res["ebur128"] = e[e.rfind("Summary:"):].strip()
# 音声の立ち上がり実測（10ms RMS が -40dBFS を超えた最初の時刻、各キュー時刻の -0.4〜+0.8 秒で探す）
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MP4, "-map", "0:a", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
h = 480; m = len(x) // h
db = 20 * np.log10(np.sqrt((x[:m * h].reshape(m, h) ** 2).mean(1)) + 1e-9)
def onset(t, lo=-0.4, hi=0.8, thr=-40):
    a, b = int((t + lo) * 100), int((t + hi) * 100)
    # 直前が静かであることを確認し、最初の超過を返す
    for i in range(a, b):
        if db[i] > thr and db[i - 5:i].max() <= thr: return round(i / 100, 2)
    return None
cues = json.load(open(os.path.join(REPO, "reports/ep01-v3-retiming/stage03-render/assembly-cues.json")))
sync = []
for cu in cues:
    seg = cu["segment"]
    pts = []
    if seg in ("01_breath",) or (seg == "10_cooldown" and cu["repetition"] > 1):
        pts = [("吸気", cu["inhale_global"]), ("呼気", cu["exhale_global"])]
    elif seg == "10_cooldown":
        pts = [("吸気", cu["inhale_global"]), ("呼気", cu["exhale_global"])]
    elif seg in ("02_neck", "03_shoulders") or (seg == "04_wrists_grip" and cu["group"] < 3):
        pts = [("カウント", cu["onset_global"])]
    elif "lower_global" in cu:
        pts = [("上げ", cu["onset_global"]), ("下げ", cu["lower_global"])]
    for k, t in pts:
        o = onset(t)
        sync.append({"segment": seg, "group": cu["group"], "rep": cu["repetition"], "what": k, "motion": t,
                     "voice_onset": o, "diff": None if o is None else round(o - t, 2)})
res["sync"] = sync
for t in [12, 60, 100, 106, 110, 140, 146, 168, 198, 204, 222, 244, 250, 268, 290, 309, 380, 404, 440, 464, 498, 528, 546, 600]:
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", MP4, "-frames:v", "1", "-vf", "scale=960:-1", os.path.join(VD, f"v3-{t:03d}.png")])
json.dump(res, open(os.path.join(HERE, "build", "verify-" + TAG + ".json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "sync"}, ensure_ascii=False, indent=1)[:3000])
bad = [s for s in sync if s["diff"] is None or abs(s["diff"]) > 0.3]
print(f"sync points {len(sync)}, |diff|>0.3 or not found: {len(bad)}")
for s in sync: print(s)
