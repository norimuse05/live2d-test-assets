#!/bin/bash
# sheet.sh out crop cellw cellh cols file...
FF="/c/Program Files/Live2D Cubism 5.3/tools/ffmpeg/ffmpeg.exe"; o=$1; cr=$2; w=$3; h=$4; cols=$5; shift 5; a="";g="";l="";y="";n=0
for f in "$@"; do a="$a -i $f"; g="$g[$n]crop=$cr,scale=$w:$h[x$n];"; l="$l[x$n]"; y="$y|$((n%cols*w))_$((n/cols*h))"; n=$((n+1)); done
"$FF" -nostdin -y -loglevel error $a -filter_complex "$g${l}xstack=inputs=$n:layout=${y#|},format=rgb24" -frames:v 1 $o
