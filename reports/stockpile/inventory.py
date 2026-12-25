import subprocess,hashlib,json,os,sys,numpy as np
R='/home/user/live2d-test-assets'
files=[l.strip() for l in open('reports/stockpile/list.txt') if l.strip()]
W,H=192,108
def frames(p,sel):
    out=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f"select='{sel}',scale={W}:{H},format=rgb24",'-vsync','0','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(out,np.uint8).reshape(-1,H,W,3).astype(np.int16)
idle=None
rows=[]
for f in files:
    p=os.path.join(R,f)
    info=json.loads(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_read_frames:format=duration','-of','json',p],capture_output=True,text=True).stdout)
    s=info['streams'][0]; n=int(s['nb_read_frames'])
    a=frames(p,f'eq(n,0)+eq(n,{n-1})')
    loop=float(np.abs(a[0]-a[-1]).mean()) if len(a)==2 else None
    if idle is None and 'idle-loop-8s' in f: idle=a[0]
    rows.append(dict(file=f,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest(),w=s['width'],h=s['height'],fps=s['r_frame_rate'],frames=n,sec=round(float(info['format']['duration']),3),first_last_diff=round(loop,2),_first=a[0],_last=a[-1]))
for r in rows:
    r['first_vs_idle']=round(float(np.abs(r['_first']-idle).mean()),2) if r['w']==1920 else None
    r['last_vs_idle']=round(float(np.abs(r['_last']-idle).mean()),2) if r['w']==1920 else None
    del r['_first'],r['_last']
json.dump(rows,open('reports/stockpile/manifest-existing.json','w'),ensure_ascii=False,indent=1)
print(len(rows))
