#!/bin/bash
# ball_comp.sh in|out  : composite 90 frames in one ffmpeg pass. Ball = same drawing as ball-press-6s at rest (centre 503,568 r78, 1012 px canvas)
FF="/c/Program Files/Live2D Cubism 5.3/tools/ffmpeg/ffmpeg.exe"; BG=C:/live2d-test/assets/refs/background/bg-livingroom-v2.1-b.png
cd C:/live2d-test/claude-work/ep07pc; k=$1; d=frames/ball-$k-3s; mkdir -p comp/ball-$k-3s
F="hypot((X-503)/78,(Y-568)/78)"; LL="min(hypot((X-503)/78+0.32,(Y-568)/78+0.38)/1.4,1)"
[ -f ball.png ] || "$FF" -y -loglevel error -f lavfi -i color=black@0:s=1012x1012:d=1,format=rgba -vf "geq=r='if(gt($F,0.955),120,clip(235*(1.1-0.5*$LL),0,255))':g='if(gt($F,0.955),55,clip(125*(1.1-0.5*$LL),0,255))':b='if(gt($F,0.955),45,clip(105*(1.1-0.5*$LL),0,255))':a='255*clip((1-$F)*80,0,1)'" -frames:v 1 ball.png
# hands behind ball (A) <-> hands in front of ball (B); swapped by a 4-frame dissolve while the hands are clear of the ball
# A = hands behind the ball, B = hands in front of it
A="[0][b1]overlay,hflip[pa];[g1][pa]overlay=454:36,format=yuva420p[A]"; B="[1][b2]overlay[x];[x][2]overlay,hflip[pb];[g2][pb]overlay=454:36,format=yuva420p[B]"
if [ $k = in ]; then FADE="fade=in:st=0.0333:d=0.4:alpha=1,"; MIX="[B]fade=in:start_frame=40:nb_frames=4:alpha=1[t];[A][t]overlay"
else FADE=""; MIX="[A]fade=in:start_frame=43:nb_frames=4:alpha=1[t];[B][t]overlay"; fi
"$FF" -nostdin -y -loglevel error -framerate 30 -i $d/full%04d.png -framerate 30 -i $d/noarms%04d.png -framerate 30 -i $d/arms%04d.png -framerate 30 -loop 1 -t 3 -i ball.png -framerate 30 -loop 1 -t 3 -i $BG -filter_complex "[3]format=rgba,${FADE}split[b1][b2];[4]split[g1][g2];$A;$B;$MIX,format=rgb24" -start_number 0 -frames:v 90 comp/ball-$k-3s/c%04d.png
