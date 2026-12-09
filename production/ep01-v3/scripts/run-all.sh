#!/bin/sh
# ep01 v3 を最初から組み直す（リポジトリのルートから: sh production/ep01-v3/scripts/run-all.sh）
# 前提: ffmpeg（libass つき）、python3＋numpy＋Pillow、fonts-noto-cjk
set -e
D=$(dirname "$0")
python3 "$D/measure-voice.py" > /dev/null
python3 "$D/build-plan-v3.py"
python3 "$D/build-ass-v3.py"
python3 "$D/build-audio-v3.py"
python3 "$D/build-overlays-v3.py"
python3 "$D/build-final-v3.py"
