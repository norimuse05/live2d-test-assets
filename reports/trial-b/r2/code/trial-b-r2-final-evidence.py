import sys,json,math,hashlib,subprocess,zipfile
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\trial-b-r2-results');E=O/'evidence';E.mkdir(exist_ok=True)
geom=json.loads((O/'geometry-final.json').read_text())
def params(f):return f/2 if f<=60 else 30 if f<=90 else (150-f)/2
def sample(obj,v):
 forms=obj['forms']
 if len(forms)==1:return np.array(forms[0]['positions']).reshape(-1,2)
 forms=sorted(forms,key=lambda z:z['keys'][0]['ExKneeR']);lo=forms[0];hi=forms[-1]
 for j in range(len(forms)-1):
  if forms[j]['keys'][0]['ExKneeR']<=v<=forms[j+1]['keys'][0]['ExKneeR']:lo,hi=forms[j:j+2];break
 a,b=lo['keys'][0]['ExKneeR'],hi['keys'][0]['ExKneeR'];t=0 if b==a else (v-a)/(b-a)
 return ((1-t)*np.array(lo['positions'])+t*np.array(hi['positions'])).reshape(-1,2)
def areas(p,idx):
 q=p[np.array(idx).reshape(-1,3)];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
frames=[];hashes=[]
for f in range(151):
 v=params(f);entry=dict(frame=f,time_seconds=round(f/30,4),parameter=v,extension_degrees=3*v,meshes={})
 for n,obj in geom.items():
  if obj['type']!='CArtMeshSource':continue
  p=sample(obj,v);ref=areas(sample(obj,0),obj['indices']);cur=areas(p,obj['indices'])
  entry['meshes'][n]=dict(vertices=len(p),triangles=len(cur),inverted_triangles=int(((ref*cur)<-1e-7).sum()),degenerate_triangles=int((np.abs(cur)<1e-6).sum()),min_abs_twice_triangle_area=float(np.abs(cur).min()))
 im=np.array(Image.open(O/'renders/sequence-final'/f'frame_{f:03d}.png').convert('RGBA'));mask=im[:,:,3]>=128
 # Structural check only: an open contour notch is not a closed alpha hole.
 roi=mask[480:620,290:470];holes=ndi.binary_fill_holes(roi)&~roi
 entry['knee_roi_closed_hole_pixels']=int(holes.sum());entry['alpha_connected_components']=int(ndi.label(mask)[1]);entry['rgba_sha256']=hashlib.sha256(im.tobytes()).hexdigest();hashes.append(entry['rgba_sha256']);frames.append(entry)
audit=dict(status='NOT_APPROVED_SOURCE_AND_POSE_SHAPE_DEFECTS',fps=30,video_frames=150,audited_samples=151,includes_terminal_pose_at_t5=True,parameter_schedule=[[0,0],[60,30],[90,30],[150,0]],triangle_inversions_total=sum(x['inverted_triangles'] for f in frames for x in f['meshes'].values()),degenerate_triangles_total=sum(x['degenerate_triangles'] for f in frames for x in f['meshes'].values()),hold_samples_equal=len(set(hashes[60:91]))==1,return_samples_equal=all(hashes[f]==hashes[150-f] for f in range(61)),limit='Numerical alpha holes/inversions do not detect open knee notches, old bent crease lines, or color seams. Those fail visual inspection.',frames=frames)
(O/'full-frame-audit.json').write_text(json.dumps(audit,indent=2))
def white(im):
 bg=Image.new('RGBA',im.size,(248,248,244,255));return Image.alpha_composite(bg,im.convert('RGBA')).convert('RGB')
def frame(f):return white(Image.open(O/'renders/sequence-final'/f'frame_{f:03d}.png'))
def sheet(ids,name,crop,columns=4,cell=(320,320)):
 cw,ch=cell;out=Image.new('RGB',(cw*columns,(ch+32)*math.ceil(len(ids)/columns)),'white');d=ImageDraw.Draw(out)
 for i,f in enumerate(ids):
  im=frame(f).crop(crop);im.thumbnail((cw,ch));x=i%columns*cw;y=i//columns*(ch+32);out.paste(im,(x+(cw-im.width)//2,y+32+(ch-im.height)//2));d.text((x+8,y+9),f'F{f:03d}  p={params(f):g}  ext={params(f)*3:g}deg',fill='black')
 out.save(E/name)
sheet([0,30,60],'poses-0-45-90.png',(0,0,900,900),3,(450,450))
sheet([0,30,45,60],'knee-defect-detail.png',(285,480,470,625),4,(370,290))
sheet([0,30,60],'far-shoe-seam.png',(330,760,500,885),3,(340,250))
for lo,hi in [(0,20),(20,40),(40,61)]:sheet(list(range(lo,hi)),f'knee-gallery-{lo:02d}-{hi-1:02d}.png',(285,480,470,625),4,(300,235))
sheet(list(range(0,151,10)),'every10-full.png',(0,0,900,900),4,(300,300))
for f in [0,30,60]:
 im=frame(f);im.thumbnail((300,300));im.save(E/f'small-frame-{f:03d}.png')
# Full visual figure at 857px high on a 1920x1080 video canvas; no warning text
# covers the knee. Filename/report label the movie diagnostic and not approved.
vdir=O/'video-frames';vdir.mkdir(exist_ok=True)
for f in range(150):
 canvas=Image.new('RGB',(1920,1080),(248,248,244));canvas.paste(frame(f),(510,90));canvas.save(vdir/f'frame_{f:03d}.png')
ff=Path('tmp/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe').resolve()
subprocess.run([str(ff),'-y','-v','error','-framerate','30','-i',str(vdir/'frame_%03d.png'),'-frames:v','150','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(E/'secchan_trialB_DIAGNOSTIC_5sec_1080p.mp4')],check=True)
subprocess.run([str(ff),'-y','-v','error','-i',str(E/'secchan_trialB_DIAGNOSTIC_5sec_1080p.mp4'),'-vf','scale=640:360','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(E/'secchan_trialB_DIAGNOSTIC_5sec_640.mp4')],check=True)
with zipfile.ZipFile(E/'all-151-renders.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted((O/'renders/sequence-final').glob('frame_*.png')):z.write(p,p.name)
print(json.dumps({k:v for k,v in audit.items() if k!='frames'}))
