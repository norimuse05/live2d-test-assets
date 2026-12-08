import subprocess, sys
R='/home/user/live2d-test-assets'
PR=f'{R}/reports/ep01-production-render/ep01-production-1080p-bg-v2.1-b.mp4'
W='/tmp/trialbuild'; OUT=sys.argv[1]
ON=[258.07,260.03,262.03,264.03,266.03,268.03]; END=270.07
UP=1.0      # 元の上げ時間（開始→一番上）
T_UP=1.2; T_HOLD=0.6; T_DN=1.2   # 合計3.0秒
LEAD=1.0; S0=ON[0]-LEAD
# filter: trim pieces from [0:v]
parts=[]; f=[]
f.append(f"[0:v]trim={S0}:{ON[0]},setpts=PTS-STARTPTS[p0]"); parts.append('[p0]')
for k,o in enumerate(ON):
    nxt=ON[k+1] if k+1<len(ON) else END
    f.append(f"[0:v]trim={o}:{o+UP},setpts=(PTS-STARTPTS)*{T_UP/UP}[u{k}]")
    f.append(f"[0:v]trim={o+UP-1/30}:{o+UP},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={T_HOLD}[h{k}]")
    f.append(f"[0:v]trim={o+UP}:{nxt},setpts=(PTS-STARTPTS)*{T_DN/(nxt-o-UP)}[d{k}]")
    parts+= [f'[u{k}]',f'[h{k}]',f'[d{k}]']
f.append(''.join(parts)+f"concat=n={len(parts)}:v=1:a=0,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,ass={W}/c.ass[v]")
BLEN=LEAD+3.0*len(ON)
n=sum(x.count('[0:v]') for x in f)
cnt=[0]
import re
def rep(m):
    cnt[0]+=1; return f'[s{cnt[0]}]'
body=re.sub(r'\[0:v\]',rep,';'.join(f))
FG=f"[0:v]trim={S0-0.5}:{END+0.5},split={n}"+''.join(f'[s{i}]' for i in range(1,n+1))+';'+body
# ASS
hdr=open(f'{W}/b.ass').read().split('[Events]')[0]+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
def ts(x): return f'0:{int(x//60):02d}:{x%60:05.2f}'
def ev(a,b,s,t): return f'Dialogue: 0,{ts(a)},{ts(b)},{s},,0,0,0,,{t}\n'
c=hdr+ev(0,BLEN,'Label','試作：3秒で1回（上で0.6秒止める）')
cues=[]
for k in range(len(ON)):
    o=LEAD+3.0*k
    c+=ev(o,o+3.0 if k<len(ON)-1 else BLEN,'CountDigit',str(k+1))
    c+=ev(o,o+1.75,'Subtitle1','上げてー'); c+=ev(o+T_UP+T_HOLD,o+2.95,'Subtitle1','下ろしてー')
    cues+=[('up.wav',o),('down.wav',o+T_UP+T_HOLD)]
open(f'{W}/c.ass','w').write(c)
ins=[];fl=[]
for i,(fn,d) in enumerate(cues):
    ins+=['-i',f'{W}/{fn}']; fl.append(f'[{i}]adelay={int(d*1000)}|{int(d*1000)}[c{i}]')
mix=';'.join(fl)+';'+''.join(f'[c{i}]' for i in range(len(cues)))+f'amix=inputs={len(cues)}:normalize=0,apad,atrim=0:{BLEN}'
subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',mix,'-ar','48000','-ac','1',f'{W}/Caud.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',PR,'-i',f'{W}/Caud.wav','-filter_complex',
  FG,
  '-map','[v]','-map','1:a','-t',str(BLEN),'-c:v','libx264','-crf','18','-r','30','-c:a','aac','-ar','48000','-ac','1',f'{W}/C.mp4'],check=True)
open(f'{W}/list3.txt','w').write(f"file '{W}/A.mp4'\nfile '{W}/C.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{W}/list3.txt','-c:v','libx264','-crf','18','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT],check=True)
print('ok')
