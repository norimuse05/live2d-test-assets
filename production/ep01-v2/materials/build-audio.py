#!/usr/bin/env python3
"""assembly-plan.json の音声イベントを 600秒のミックスWAVに合成する。
行ファイル・カウント拍は 48kHz mono s16 と仮定し、numpy で加算する。
出力: ep01-audio-mix.wav（48kHz mono）。その後 ffmpeg loudnorm で -15 LUFS に正規化する。
"""
import json, os, wave
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(BASE, "assembly-plan.json")
OUT = os.path.join(BASE, "assembly", "ep01-audio-mix.wav")
SR = 48000
TOTAL = 600.0

def read_wav(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR, (path, w.getframerate())
        assert w.getnchannels() == 1, (path, w.getnchannels())
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    return data

def main():
    with open(PLAN) as f:
        plan = json.load(f)
    buf = np.zeros(int(TOTAL * SR), dtype=np.float64)
    for ev in plan["audio"]:
        data = read_wav(ev["file"])
        # カウント拍は count-master-v1.wav 由来で、ナレーション行より約15dB小さい
        # （master peak -13.6dBFS に対し行は約-0.1dBFS）。声そのものは変えず、
        # ミックス時のレベルだけ +12dB（x4.0）して聞こえる大きさに揃える。
        if "count-beats" in ev["file"]:
            data = data * 4.0
        start = int(round(ev["start"] * SR))
        end = start + len(data)
        if end > len(buf):
            print(f"WARNING: {ev['label']} overflows total ({end/SR:.2f}s)")
            data = data[: len(buf) - start]
            end = len(buf)
        buf[start:end] += data
    peak = np.max(np.abs(buf))
    print(f"events: {len(plan['audio'])}, peak before norm: {peak:.3f}")
    # クリッピング回避のためピークを 0.95 に収める（loudnorm 前の安全域）
    if peak > 0.95:
        buf *= 0.95 / peak
        print(f"scaled by {0.95/peak:.3f}")
    out = np.clip(buf, -1.0, 1.0)
    pcm = (out * 32767).astype(np.int16)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
