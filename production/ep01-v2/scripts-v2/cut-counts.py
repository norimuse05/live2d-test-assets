#!/usr/bin/env python3
"""count-master-v1.wav（5.44秒、1〜10を連続発話）を拍ごとに切り出す。
v1 の切り出し記録がリポジトリに無いため、v2 で RMS・高域比・有声度から境界を再判定した。
各ファイルは発話開始の約10ms前から、10msのフェードイン/アウト付き。"""
import wave, numpy as np, sys, os
SRC, OUT = sys.argv[1], sys.argv[2]
SR = 48000
CUTS = {  # (start, end) 秒。音素の読み: i-chi / ni / s-an / sh-i / go / ro-ku / shi-chi / ha-chi / kyu / ju
 "count-01-ichi.wav": (0.02, 0.38), "count-02-ni.wav": (0.41, 0.72),
 "count-03-san.wav": (1.00, 1.46), "count-04-shi.wav": (1.51, 1.92),
 "count-05-go.wav": (2.26, 2.60), "count-06-roku.wav": (2.72, 3.10),
 "count-07-nana.wav": (3.22, 3.55), "count-08-hachi.wav": (3.80, 4.20),
 "count-09-kyu.wav": (4.47, 4.85), "count-10-ju.wav": (5.02, 5.44),
}
w = wave.open(SRC); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64)
os.makedirs(OUT, exist_ok=True)
fade = int(0.01 * SR)
for name, (a, b) in CUTS.items():
    seg = x[int(a * SR):int(b * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(os.path.join(OUT, name), "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR)
        o.writeframes(seg.astype(np.int16).tobytes())
    print(name, a, b)
