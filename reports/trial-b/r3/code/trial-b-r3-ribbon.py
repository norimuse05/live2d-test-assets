import sys,json,math
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
OLD=Path(r'C:\live2d-test\trial-b-r2-results');O=Path(r'C:\live2d-test\trial-b-r3-results');M=O/'materials';M.mkdir(parents=True,exist_ok=True)
for d in ['inspection','backups','renders']:(O/d).mkdir(exist_ok=True)
leg=Image.new('RGBA',(1024,1536))
for n in ['foot_r','shin_r','thigh_r']:leg=Image.alpha_composite(leg,Image.open(OLD/'materials'/f'{n}.png').convert('RGBA'))
leg.save(M/'leg_r_original.png')
body=Image.open(OLD/'materials/static_body.png').convert('RGBA');body.save(M/'static_body.png')
alpha=np.array(leg)[:,:,3]>0;K=np.array([286.,930.]);rad=100.;arc_len=math.pi*50
stations=[]
for x in np.arange(710,386,-4):stations.append(dict(kind='prox',x=float(x)))
for s in np.linspace(0,1,49):stations.append(dict(kind='arc',s=float(s)))
for y in np.arange(1034,1497,4):stations.append(dict(kind='dist',y=float(y)))
def source_center(st):
 if st['kind']=='prox':return np.array([st['x'],930.]),np.array([0.,-1.])
 if st['kind']=='dist':return np.array([286.,st['y']]),np.array([-1.,0.])
 a=-math.pi/2-math.pi/2*st['s'];n=np.array([math.cos(a),math.sin(a)]);return K+np.array([rad,rad])+rad*n,n
def extent(c,n):
 ds=np.arange(-220,221);p=np.rint(c+ds[:,None]*n).astype(int);valid=(p[:,0]>=0)&(p[:,0]<1024)&(p[:,1]>=0)&(p[:,1]<1536)
 hit=valid.copy();hit[valid]=alpha[p[valid,1],p[valid,0]]
 if not hit.any():
  if c[0]>700:return (-70.,70.)
  return (-80.,180.)
 return float(ds[hit].min()-12),float(ds[hit].max()+12)
src=[]
for st in stations:
 c,n=source_center(st);lo,hi=extent(c,n);st['bounds']=[lo,hi]
 for z in np.linspace(lo,hi,17):src.append((c+n*z).tolist())
src=np.array(src);indices=[]
for j in range(len(stations)-1):
 for k in range(16):
  a=j*17+k;b=a+1;c=a+17;d=c+1;indices.extend([a,c,b,b,c,d])
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def target(v):
 theta=math.radians(3*v);beta=math.pi/2-theta;R=arc_len/beta if beta>1e-8 else 1e20;trim=R*math.tan(beta/2) if beta>1e-8 else arc_len/2
 u=np.array([-math.sin(theta),math.cos(theta)]);pts=[]
 for st in stations:
  typ=st['kind']
  if typ=='prox':
   offset=(trim-rad)*(1-smooth((st['x']-386)/140));c=np.array([st['x']+offset,930.]);n=np.array([0.,-1.])
  elif typ=='dist':
   offset=(trim-rad)*(1-smooth((st['y']-1030)/140));c=K+u*(st['y']-930+offset);n=np.array([-math.cos(theta),-math.sin(theta)])
  else:
   s=st['s'];a=beta*s
   # Stable circle integration at beta->0.
   dx=-arc_len*s if beta<1e-8 else -R*math.sin(a)
   dy=0 if beta<1e-8 else R*(1-math.cos(a))
   c=K+np.array([trim+dx,dy]);n=np.array([-math.sin(a),-math.cos(a)])
  lo,hi=st['bounds'];weight=0.;outer=inner=0.
  if typ=='arc':
   weight=v/30;outer=80*(1-st['s'])+66*st['s'];inner=80*(1-st['s'])+68*st['s']
  elif typ=='prox':weight=v/30*(1-smooth((st['x']-386)/80));outer=80;inner=80
  else:weight=v/30*(1-smooth((st['y']-1030)/100));outer=66;inner=68
  for z in np.linspace(lo,hi,17):
   ratio=outer/max(10,hi-12) if z>=0 else inner/max(10,-lo-12)
   zz=z*((1-weight)+weight*ratio) if weight else z
   pts.append((c+n*zz).tolist())
 return np.array(pts)
# Native source is original canvas + 384px. All form positions are native canvas.
keys={str(v):((target(v)+[384,0]).reshape(-1).tolist()) for v in np.arange(0,30.001,2.5)}
src_native=src+[384,0]
tri=np.array(indices).reshape(-1,3)
def area(p):
 q=p[tri];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
sa=area(src);assert np.min(np.abs(sa))>1e-6
for v,p in keys.items():
 aa=area(np.array(p).reshape(-1,2));assert np.all(sa*aa>0),(v,float((sa*aa).min()))
# Raster source-coverage check; only the original leg alpha is used as texture.
coverage=Image.new('1',(1024,1536));dd=ImageDraw.Draw(coverage)
for t in tri:dd.polygon([tuple(src[i]) for i in t],fill=1)
missing=alpha&~np.array(coverage,dtype=bool);Image.fromarray((missing*255).astype('uint8')).save(O/'inspection/ribbon-uncovered-alpha.png')
audit=dict(vertices=len(src),triangles=len(tri),keys=len(keys),uncovered_source_alpha_pixels=int(missing.sum()),pivot_master=K.tolist(),arc_length=arc_len,method='single connected deforming right-leg material; exact original neutral texture; rounded-bend station grid and independently designed pose centerlines')
(O/'ribbon.json').write_text(json.dumps(dict(source_positions=src_native.reshape(-1).tolist(),indices=indices,keyforms=keys,stations=stations,audit=audit)))
(O/'ribbon-audit.json').write_text(json.dumps(audit,indent=2))
psd=PSDImage.new('RGBA',(1536,1536))
for n,im in [('static_body',body),('leg_r',leg)]:
 box=im.getbbox();box=(max(0,box[0]-16),max(0,box[1]-16),min(1024,box[2]+16),min(1536,box[3]+16));PixelLayer.frompil(im.crop(box),psd,n,left=box[0]+384,top=box[1])
psd.save(M/'secchan_trialB_r3_geometry.psd')
print(json.dumps(audit))
