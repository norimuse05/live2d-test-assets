#!/bin/sh
# 第2本目 組み立て一式（リポジトリ直下で実行）。肩回しを差し替えるときは build-plan-ep02.py の SHOULDER を直して全部回す
set -e
python3 production/ep02/scripts/build-plan-ep02.py
python3 production/ep02/scripts/build-ass-ep02.py
python3 production/ep02/scripts/build-audio-ep02.py
python3 production/ep02/scripts/build-video-ep02.py
python3 production/ep02/scripts/build-final-ep02.py
