# p1_check.py name  : numeric self-check on the finished MP4 (gray/RGB mean abs diff, 0-255)
import sys, subprocess, json, re
FF="C:/Program Files/Live2D Cubism 5.3/tools/ffmpeg/ffmpeg.exe"; W="C:/live2d-test/claude-work/stockpile/"; V3="C:/live2d-test/repo/reports/ep03-motion/video/"; V4="C:/live2d-test/repo/reports/ep04-motion/video/"
n=sys.argv[1]; feet="feet" in n; S=512 if feet else 960; H=512 if feet else 540
def dec(p, vf, w, h):
    r=subprocess.run([FF,"-nostdin","-loglevel","error","-i",p,"-vf",vf+f"scale={w}:{h}:flags=area,format=rgb24","-f","rawvideo","-"],capture_output=True); assert not r.stderr, r.stderr[:300]
    b=r.stdout; k=w*h*3; assert len(b)%k==0; return [b[i:i+k] for i in range(0,len(b),k)]
def diff(a,b):   # C-speed mean abs diff via ffmpeg-free trick: sample every 7th byte
    x=a[::7]; y=b[::7]; return sum(abs(i-j) for i,j in zip(x,y))/len(x)
fr=dec(W+f"mp4/{n}.mp4","",S,H); sec=int(re.search(r"-(\d+)s",n).group(1))
o={"clip":n,"frames":len(fr),"frames_ok":len(fr)==sec*30,"first_last_diff":round(diff(fr[0],fr[-1]),4)}
step=[diff(fr[i],fr[i+1]) for i in range(0,len(fr)-1,2)]
o["step_median"]=round(sorted(step)[len(step)//2],4); o["step_max"]=round(max(step),4)
if not feet:
    idle=dec(V3+"idle-loop-8s-1080p.mp4","select=eq(n\\,0),",S,H)[0]
    o["first_vs_idle"]=round(diff(fr[0],idle),4); o["last_vs_idle"]=round(diff(fr[-1],idle),4)
    if n!="forward-raise-6s-1080p":
        cyc=dec(W+"mp4/forward-raise-6s-1080p.mp4","select=eq(n\\,0)+eq(n\\,179),",S,H)
        o["join_with_cycle"]=round(diff(fr[-1],cyc[0]) if "-in-" in n else diff(fr[0],cyc[1]),4)
else:
    c=n.replace("-feet-2048",""); x,y,s=(870,510,500) if "right" in c else (270,510,500) if "left" in c else (760,656 if "march" in c else 630,400)
    full=dec((V4 if "march" in c else V3)+c+"-1080p.mp4",f"crop={s}:{s}:{x}:{y},",256,256); z=dec(W+f"mp4/{n}.mp4","",256,256)
    d=lambda k:sum(diff(full[i],z[(i+k)%len(z)]) for i in range(0,len(z),6))/len(range(0,len(z),6))
    o["vs_fullbody"]={str(k):round(d(k),3) for k in (-6,-2,0,2,6)}   # smallest at 0 = same phase
print(json.dumps(o),flush=True)
