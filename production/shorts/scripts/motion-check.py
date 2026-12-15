#!/usr/bin/env python3
"""公開前チェック: Shortsの画面変化量（2026-12-15 dot深掘り review-dot.md §4 と同じ物差し）。
135x240・4fps・グレースケールにして、隣り合うコマで輝度差が12を超えた画素の割合（%）を平均する。
区間は 冒頭 0〜3秒 と 序盤 3〜10秒。両方 0.3% 未満なら「作り直し候補」と出す（work-orders/shorts-closing-fix-20261215）。
※補助指標。動いていても読めない動き（正面の手首など）は外れるので、最後は「一緒にやれるか」を実寸で見る。
使い方: python3 motion-check.py <mp4> [<mp4> ...]"""
import subprocess, sys
import numpy as np

W, H, FPS, THR, LOW = 135, 240, 4, 12, 0.3

def frames(path, t0, t1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", path,
                          "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)

def rate(path, t0, t1):
    f = frames(path, t0, t1 + 1.0 / FPS)  # 区間の頭と終わりのコマの差まで入れる
    if len(f) < 2: return 0.0
    return float((np.abs(np.diff(f, axis=0)) > THR).mean() * 100)

def main(paths):
    print(f"{'file':52s} {'0-3s':>7s} {'3-10s':>7s}  判定")
    for p in paths:
        a, b = rate(p, 0, 3), rate(p, 3, 10)
        flag = "作り直し候補（両方0.3%未満）" if a < LOW and b < LOW else ("冒頭が静止気味" if a < LOW else "OK")
        print(f"{p.split('/')[-1]:52s} {a:6.2f}% {b:6.2f}%  {flag}")

if __name__ == "__main__":
    main(sys.argv[1:])
