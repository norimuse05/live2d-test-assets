import sys,json,math,hashlib,subprocess,zipfile
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\trial-b-r3-results');E=O/'evidence';E.mkdir(exist_ok=True);A=Path(r'C:\live2d-test\trial-b-r2-results')
geom=json.loads((O/'geometry-final.json').read_text())
def value(f):return f/2 if f<=60 else 30 if f<=90 else (150-f)/2
def sample(o,v):
 fs=o['forms']
 if len(fs)==1:return np.array(fs[0]['positions']).reshape(-1,2)
 fs=sorted(fs,key=lambda f:f['keys'][0]['ExKneeR'])
 for a,b in zip(fs,fs[1:]):
  va,vb=a['keys'][0]['ExKneeR'],b['keys'][0]['ExKneeR']
  if va<=v<=vb:
   t=(v-va)/(vb-va);return ((1-t)*np.array(a['positions'])+t*np.array(b['positions'])).reshape(-1,2)
 raise ValueError(v)
def area(p,idx):
 q=p[np.array(idx).reshape(-1,3)];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
frames=[];hashes=[]
for f in range(151):
 v=value(f);meshes={}
 for guid,o in geom.items():
  ref=area(sample(o,0),o['indices']);cur=area(sample(o,v),o['indices'])
  meshes[guid]=dict(name=o['name'],vertices=len(o['source_positions'])//2,triangles=len(cur),inversions=int((ref*cur< -1e-6).sum()),degenerate=int((np.abs(cur)<1e-6).sum()))
 im=np.array(Image.open(O/'renders/final'/f'frame_{f:03d}.png').convert('RGBA'));mask=im[:,:,3]>=128;roi=mask[470:650,280:480];holes=ndi.binary_fill_holes(roi)&~roi
 sha=hashlib.sha256(im.tobytes()).hexdigest();hashes.append(sha)
 frames.append(dict(frame=f,time=round(f/30,4),parameter=v,extension_degrees=v*3,meshes=meshes,knee_roi_closed_hole_pixels=int(holes.sum()),rgba_sha256=sha))
audit=dict(status='visual target 95: final review pending',audited_frames=151,fps=30,video_frames=150,video_duration_seconds=5.0,triangle_inversions=sum(m['inversions'] for f in frames for m in f['meshes'].values()),degenerate_triangles=sum(m['degenerate'] for f in frames for m in f['meshes'].values()),knee_roi_max_closed_hole_px=max(f['knee_roi_closed_hole_pixels'] for f in frames),hold_identical=len(set(hashes[60:91]))==1,raise_return_identical=all(hashes[f]==hashes[150-f] for f in range(61)),frames=frames)
(O/'full-frame-audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps({k:v for k,v in audit.items() if k!='frames'}),flush=True)
def white(im):return Image.alpha_composite(Image.new('RGBA',im.size,(248,248,244,255)),im.convert('RGBA')).convert('RGB')
def image(f,root=O,seq='final'):return white(Image.open(root/'renders'/seq/f'frame_{f:03d}.png'))
def sheet(ids,name,crop,columns=4,size=(300,300)):
 cw,ch=size;out=Image.new('RGB',(cw*columns,(ch+30)*math.ceil(len(ids)/columns)),'white');dd=ImageDraw.Draw(out)
 for i,f in enumerate(ids):
  im=image(f).crop(crop);im.thumbnail((cw,ch));x=i%columns*cw;y=i//columns*(ch+30);out.paste(im,(x+(cw-im.width)//2,y+30+(ch-im.height)//2));dd.text((x+6,y+8),f'F{f:03d} / P{value(f):g} / {value(f)*3:g}deg',fill='black')
 out.save(E/name)
sheet([0,30,60],'poses-0-45-90.png',(0,0,900,900),3,(450,450))
sheet(range(0,151,10),'every10-full.png',(0,0,900,900),4,(300,300))
for lo,hi in [(0,20),(20,40),(40,61)]:sheet(list(range(lo,hi)),f'knee-gallery-{lo:02d}-{hi-1:02d}.png',(280,470,480,650),4,(320,290))
out=Image.new('RGB',(1200,620),'white');dd=ImageDraw.Draw(out)
for row,f in enumerate([30,60]):
 for col,(label,root,seq) in enumerate([('Before r2',A,'sequence-final'),('After r3',O,'final')]):
  im=image(f,root,seq).crop((285,470,500,650)).resize((360,300));x=col*600;y=row*310;out.paste(im,(x+15,y+26));dd.text((x+10,y+7),label+f' F{f}',fill='black')
out.save(E/'knee-before-after.png')
for f in [0,30,60]:
 im=image(f);im.thumbnail((300,300));im.save(E/f'small-frame-{f:03d}.png')
font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',28)
vdir=O/'video-frames';vdir.mkdir(exist_ok=True);cdir=O/'comparison-frames';cdir.mkdir(exist_ok=True)
for f in range(150):
 im=image(f);canvas=Image.new('RGB',(1920,1080),(248,248,244));canvas.paste(im,(510,90));canvas.save(vdir/f'frame_{f:03d}.png')
 comp=Image.new('RGB',(1920,1080),(248,248,244));comp.paste(image(f,A,'sequence-final'),(30,90));comp.paste(im,(990,90));draw=ImageDraw.Draw(comp);draw.text((50,28),'Before r2',font=font,fill=(40,40,40));draw.text((1010,28),'After r3',font=font,fill=(40,40,40));comp.save(cdir/f'frame_{f:03d}.png')
ff=Path('tmp/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe').resolve()
for src,name in [(vdir,'secchan_trialB_r3_5sec_1080p.mp4'),(cdir,'before-after_5sec_1080p.mp4')]:
 subprocess.run([str(ff),'-y','-v','error','-framerate','30','-i',str(src/'frame_%03d.png'),'-frames:v','150','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(E/name)],check=True)
subprocess.run([str(ff),'-y','-v','error','-i',str(E/'secchan_trialB_r3_5sec_1080p.mp4'),'-vf','scale=640:360','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(E/'secchan_trialB_r3_5sec_640.mp4')],check=True)
for f in [0,30,60,75]:
 subprocess.run([str(ff),'-y','-v','error','-i',str(E/'secchan_trialB_r3_5sec_1080p.mp4'),'-vf',f'select=eq(n\\,{f})','-frames:v','1',str(E/f'encoded-frame-{f:03d}.png')],check=True)
 Image.open(E/f'encoded-frame-{f:03d}.png').crop((790,560,990,740)).save(E/f'encoded-knee-{f:03d}-actual.png')
check=subprocess.run([str(ff),'-v','info','-i',str(E/'secchan_trialB_r3_5sec_1080p.mp4'),'-f','null','-'],capture_output=True,text=True,check=True)
(O/'video-decode-verification.txt').write_text('\n'.join(x.rstrip() for x in check.stderr.splitlines())+'\n')
print('VIDEOS COMPLETE',flush=True)
