#!/usr/bin/env python3
"""plan-ep02.json の音声イベントをミックスし、第1本目 v3 と同じ値でラウドネスを整える -> build/ep02-audio-norm.wav
- 「いち、に、さん、し」は第1本目と同じ count-master-v1.wav の拍（production/ep01-v2/scripts-v2/cut-counts.py の境界）
  を ×4.0（+12dB）で使う。ゆっくり版の「いち。」「に。」は第2本目の固定素材（そのままの大きさ）
- loudnorm I=-14.6:TP=-1.0 ＋ alimiter 0.80（第1本目: AAC 後 -15.5 LUFS／ピーク -1.7dBFS）"""
import json, os, subprocess, wave, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build")
PLAN = json.load(open(os.path.join(BUILD, "plan-ep02.json")))
SR = 48000; TOTAL = PLAN["total"]

def cut_counts():
    tmp = os.path.join(BUILD, "count-beats-src")
    subprocess.run(["python3", os.path.join(REPO, "production/ep01-v2/scripts-v2/cut-counts.py"),
                    os.path.join(REPO, "production/ep01-v2/materials/count-master-v1.wav"), tmp], check=True, stdout=subprocess.DEVNULL)
    os.makedirs(os.path.join(BUILD, "count-beats"), exist_ok=True)
    for i, n in enumerate(["ichi", "ni", "san", "shi"], 1):
        os.replace(os.path.join(tmp, f"count-{i:02d}-{n}.wav"), os.path.join(BUILD, "count-beats", f"count-{i:02d}.wav"))

def read(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, p
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768

def main():
    cut_counts()
    buf = np.zeros(int(TOTAL * SR) + SR)
    fade = int(0.005 * SR)
    for e in PLAN["audio"]:
        full = read(os.path.join(REPO, e["file"]))
        a = int(round(e["src_in"] * SR)); b = len(full) if e["src_out"] is None else int(round(e["src_out"] * SR))
        x = full[a:b].copy()
        if a > 0: x[:fade] *= np.linspace(0, 1, fade)
        if b < len(full): x[-fade:] *= np.linspace(1, 0, fade)
        if "count-beats" in e["file"]:
            x *= 4.0
        s = int(round(e["start"] * SR))
        assert s >= 0 and s + len(x) <= len(buf), (e["label"], e["start"])
        buf[s:s + len(x)] += x
    buf = buf[:int(TOTAL * SR)]
    peak = np.abs(buf).max()
    if peak > 0.95: buf *= 0.95 / peak
    mix = os.path.join(BUILD, "ep02-audio-mix.wav")
    with wave.open(mix, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    norm = os.path.join(BUILD, "ep02-audio-norm.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af",
                    "loudnorm=I=-14.6:TP=-1.0:LRA=11,aresample=48000,alimiter=limit=0.80:level=disabled:attack=2:release=50",
                    "-ar", "48000", "-ac", "1", "-t", str(TOTAL), norm], check=True)
    print(f"events {len(PLAN['audio'])}, pre-norm peak {peak:.3f}; wrote {norm}")

if __name__ == "__main__":
    main()
