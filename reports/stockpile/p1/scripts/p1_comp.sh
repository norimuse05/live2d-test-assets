#!/bin/bash
# p1_comp.sh name still|video : figure mirrored once on bg-livingroom-v2.1-b; feet = crop of the 1080p layout scaled to 2048
FF="/c/Program Files/Live2D Cubism 5.3/tools/ffmpeg/ffmpeg.exe"; BG=C:/live2d-test/assets/refs/background/bg-livingroom-v2.1-b.png
cd C:/live2d-test/claude-work/stockpile; n=$1; d=frames/$n
case $n in *right*) P=882; X=532; Y=104; WX=870; WY=510; S=500;; *left*) P=882; X=229; Y=104; WX=270; WY=510; S=500;; *) P=1012; X=454; Y=36; WX=760; WY=630; S=400;; esac
[[ $n == march* ]] && WY=656   # hides the inner-thigh gap when a leg lifts
if [[ $n == *feet* ]]; then
 E=$(awk "BEGIN{print 2048/$S}"); W=$(awk "BEGIN{printf \"%d\",$P*2048/$S+.5}"); OX=$(awk "BEGIN{printf \"%d\",($X-$WX)*2048/$S-.5}"); OY=$(awk "BEGIN{printf \"%d\",($Y-$WY)*2048/$S-.5}")
 G="[0]crop=$S:$S:$WX:$WY,scale=2048:2048:flags=bicubic[g];[1]hflip,scale=$W:$W:flags=lanczos[p];[g][p]overlay=$OX:$OY:format=gbrp"; BR=12M
else G="[1]hflip[p];[0][p]overlay=$X:$Y:format=gbrp"; BR=8M; fi
if [ "$2" = still ]; then mkdir -p stills; shift 2
 for a in "$@"; do lab=${a%%:*}; f=${a##*:}; "$FF" -nostdin -y -loglevel error -i $BG -i $d/f$f.png -filter_complex "$G,format=rgb24" -frames:v 1 stills/$n-$lab.png; done
else mkdir -p mp4
 "$FF" -nostdin -y -loglevel error -loop 1 -framerate 30 -i $BG -framerate 30 -i $d/f%04d.png -filter_complex "${G/:format=gbrp/:format=gbrp:shortest=1},format=yuv420p" -c:v h264_mf -rate_control cbr -b:v $BR -g 30 -r 30 -an -movflags +faststart mp4/$n.mp4
fi
