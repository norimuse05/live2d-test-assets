#!/usr/bin/env python3
"""plan-v3.json の音声イベントを 604秒のミックスに合成し、ラウドネスを整える。
1) count-master-v1.wav を v2 と同じ境界（scripts-v2/cut-counts.py）で切り、count-01〜04.wav を作る
2) numpy で加算（行ファイルの src_in〜src_out 区間だけを使う。前半/後半に切った行は切り口に5msフェード）
   カウント拍は v2 と同じく ×4.0（+12dB）でナレーションと大きさを揃える
3) ffmpeg loudnorm（I=-14.6:TP=-1.0）＋リミッター（-1.9dB）。AAC 192k に変換した後の実測で -15.5 LUFS／ピーク -1.7dBFS になる値。
   v2 と同じ I=-15:TP=-1.5 だけでは AAC 後のピークが -0.2dBFS まで上がったため→ build/ep01-audio-norm-v3.wav"""
import json, os, subprocess, wave, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build")
PLAN = json.load(open(os.path.join(BUILD, "plan-v3.json")))
SR = 48000
TOTAL = PLAN["total"]  # 604.0

def cut_counts():
    out = os.path.join(BUILD, "count-beats-v2names")
    subprocess.run(["python3", os.path.join(REPO, "production/ep01-v2/scripts-v2/cut-counts.py"),
                    os.path.join(REPO, "production/ep01-v2/materials/count-master-v1.wav"), out], check=True,
                   stdout=subprocess.DEVNULL)
    os.makedirs(os.path.join(BUILD, "count-beats"), exist_ok=True)
    for i, n in enumerate(["ichi", "ni", "san", "shi"], 1):
        os.replace(os.path.join(out, f"count-{i:02d}-{n}.wav"), os.path.join(BUILD, "count-beats", f"count-{i:02d}.wav"))

def read(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, p
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768

def main():
    cut_counts()
    buf = np.zeros(int(TOTAL * SR))
    fade = int(0.005 * SR)
    for e in PLAN["audio"]:
        x = read(e["file"])
        a = int(round(e["src_in"] * SR)); b = len(x) if e["src_out"] is None else int(round(e["src_out"] * SR))
        x = x[a:b].copy()
        if e["src_in"] > 0: x[:fade] *= np.linspace(0, 1, fade)
        if e["src_out"] is not None and b < int(round(read(e["file"]).size)): x[-fade:] *= np.linspace(1, 0, fade)
        if "count-beats" in e["file"]:
            x *= 4.0
        s = int(round(e["start"] * SR))
        assert s >= 0 and s + len(x) <= len(buf), (e["label"], e["start"])
        buf[s:s + len(x)] += x
    peak = np.abs(buf).max()
    if peak > 0.95:
        buf *= 0.95 / peak
    mix = os.path.join(BUILD, "ep01-audio-mix-v3.wav")
    with wave.open(mix, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    norm = os.path.join(BUILD, "ep01-audio-norm-v3.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", "loudnorm=I=-14.6:TP=-1.0:LRA=11,aresample=48000,alimiter=limit=0.80:level=disabled:attack=2:release=50",
                    "-ar", "48000", "-ac", "1", "-t", str(TOTAL), norm], check=True)
    print(f"events {len(PLAN['audio'])}, pre-norm peak {peak:.3f}; wrote {norm}")

if __name__ == "__main__":
    main()
