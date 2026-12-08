import subprocess, sys, os
R='/home/user/live2d-test-assets'
V2=f'{R}/production/ep01-v2/ep01-assembled-v2.mp4'
PR=f'{R}/reports/ep01-production-render/ep01-production-1080p-bg-v2.1-b.mp4'
CUE=f'{R}/production/ep01-v2/materials/voice-lines/s06-arms-03.wav'
OUT=sys.argv[1]; W='/tmp/trialbuild'
A0,A1=256.6,270.6          # 現行（v2完成版）
B0,B1=257.07,270.07        # 本番レンダー: 1回目の開始258.07の1秒前から6回分
ONSET0=2.0; PER=4.0; N=6; BLEN=(B1-B0)*2
style_hdr='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Subtitle1,Noto Sans CJK JP,60,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,4,2,0,2,80,80,90,1
Style: CountDigit,Noto Sans CJK JP,200,&H001F39E5,&H000000FF,&H00FFFFFF,&H00000000,-1,0,0,0,100,100,0,0,1,10,0,3,0,44,40,1
Style: Label,Noto Sans CJK JP,56,&H00FFFFFF,&H000000FF,&H00000000,&H0030422F,-1,0,0,0,100,100,0,0,4,2,0,7,40,40,36,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60; return f'{h}:{m:02d}:{s:05.2f}'
def ev(a,b,st,tx): return f'Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{tx}\n'
open(f'{W}/a.ass','w').write(style_hdr+ev(0,A1-A0,'Label','いま：2秒で1回'))
b=style_hdr+ev(0,BLEN,'Label','試作：4秒で1回（0.5倍スロー）')
for k in range(N):
    o=ONSET0+PER*k; nxt=o+PER if k<N-1 else BLEN
    b+=ev(o,nxt,'CountDigit',str(k+1))
    b+=ev(o,o+1.9,'Subtitle1','上げてー')
    b+=ev(o+2.0,o+3.9,'Subtitle1','下ろしてー')
open(f'{W}/b.ass','w').write(b)
# cue split: 上げてー 0.30-0.97 / 下ろしてー 0.99-1.76
subprocess.run(['ffmpeg','-v','error','-y','-i',CUE,'-af','atrim=0.30:0.97,asetpts=PTS-STARTPTS,afade=t=out:st=0.62:d=0.05','-ar','48000','-ac','1',f'{W}/up.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',CUE,'-af','atrim=0.99:1.76,asetpts=PTS-STARTPTS,afade=t=in:d=0.01','-ar','48000','-ac','1',f'{W}/down.wav'],check=True)
# Part A
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(A0),'-t',str(A1-A0),'-i',V2,'-vf',f'ass={W}/a.ass','-af','afade=t=out:st=13.6:d=0.4','-c:v','libx264','-crf','18','-r','30','-c:a','aac','-ar','48000','-ac','1',f'{W}/A.mp4'],check=True)
# Part B audio: cues
ins=[]; flt=[]; idx=0
for k in range(N):
    o=ONSET0+PER*k
    for f,d in (('up.wav',o),('down.wav',o+2.0)):
        ins+=['-i',f'{W}/{f}']; flt.append(f'[{idx}]adelay={int(d*1000)}|{int(d*1000)}[c{idx}]'); idx+=1
mix=''.join(f'[c{i}]' for i in range(idx))+f'amix=inputs={idx}:normalize=0,apad,atrim=0:{BLEN}'
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(flt)+';'+mix,'-ar','48000','-ac','1',f'{W}/Baud.wav'],check=True)
# Part B video: 0.5x with motion interpolation
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(B0),'-t',str(B1-B0),'-i',PR,'-i',f'{W}/Baud.wav','-filter_complex',
  f"[0:v]setpts=2*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,ass={W}/b.ass[v]",
  '-map','[v]','-map','1:a','-t',str(BLEN),'-c:v','libx264','-crf','18','-r','30','-c:a','aac','-ar','48000','-ac','1',f'{W}/B.mp4'],check=True)
# concat
open(f'{W}/list.txt','w').write(f"file '{W}/A.mp4'\nfile '{W}/B.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{W}/list.txt','-c:v','libx264','-crf','18','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
print('ok')
