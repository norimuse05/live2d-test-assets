#!/usr/bin/env python3
"""声ファイルの発話区間を実測する（20ms窓RMS > -35dBFS を発話とみなす）。
出力: voice-measure.json  {label: {dur, lead, tail_end, segments:[[s,e],...]}}"""
import json, os, glob, wave, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
V2 = os.path.join(REPO, "production/ep01-v2/materials/voice-lines")
V3 = os.path.join(HERE, "materials")
def load(p):
    with wave.open(p) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(n), dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    x = x.reshape(-1, ch).mean(1) / (2 ** (8 * sw - 1))
    return x, sr
def segs(x, sr, thr=-35.0, win=0.02, gap=0.12):
    h = int(sr * win); m = len(x) // h
    r = np.sqrt((x[:m * h].reshape(m, h) ** 2).mean(1) + 1e-12)
    on = 20 * np.log10(r) > thr
    out = []; s = None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None: out.append([s * win, i * win]); s = None
    if s is not None: out.append([s * win, m * win])
    merged = []
    for a, b in out:
        if merged and a - merged[-1][1] < gap: merged[-1][1] = b
        else: merged.append([a, b])
    return [[round(a, 3), round(b, 3)] for a, b in merged]
res = {}
files = sorted(glob.glob(os.path.join(V2, "*.wav"))) + sorted(glob.glob(os.path.join(V3, "s03-neck-0*-v3.wav")))
for f in files:
    x, sr = load(f); sg = segs(x, sr)
    lab = os.path.basename(f)[:-4]
    res[lab] = {"sr": sr, "dur": round(len(x) / sr, 3), "lead": sg[0][0] if sg else 0,
                "speech_end": sg[-1][1] if sg else 0, "segments": sg}
json.dump(res, open(os.path.join(HERE, "scripts", "voice-measure.json"), "w"), indent=1, ensure_ascii=False)
for k, v in res.items():
    print(k, v["sr"], v["dur"], v["lead"], v["speech_end"], len(v["segments"]))
