import sys,json,hashlib,struct,zlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ndi
O=Path(r'C:\live2d-test\trial-b-results');O.mkdir(exist_ok=True)
for d in ['materials','inspection','backups']:(O/d).mkdir(exist_ok=True)
src=Path(r'C:\live2d-test\assets\reports\trial-b-side-r2\secchan_trialB_side_B_r2.png')
a=np.array(Image.open(src).convert('RGB'));h,w=a.shape[:2]
r,g,b=a.astype(np.int16).transpose(2,0,1)
purple=(b-np.maximum(r,g)>14)&(b>65)&(r-g>-8)&(r-g<42)
seed=np.zeros((h,w),bool);seed[0]=purple[0];seed[-1]=purple[-1];seed[:,0]=purple[:,0];seed[:,-1]=purple[:,-1]
exterior=ndi.binary_propagation(seed,mask=purple)
# No purple belongs to this character's clothes/skin/hair. Include enclosed
# background gaps (between the ankles) in the background, with the same guard.
core=~purple
protected=ndi.binary_dilation(core,iterations=2)
safe=~protected
flat=a.copy();flat[safe]=(112,99,168)
Image.fromarray(flat).save(O/'materials/master-flat.png')
Image.fromarray((protected*255).astype('uint8')).save(O/'materials/person-protected-mask.png')
Image.fromarray((safe*255).astype('uint8')).save(O/'materials/safe-background-mask.png')
diff=np.any(a!=flat,axis=2)
bg_audit=dict(input_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),input_width=w,input_height=h,background_color='#7063A8',method='purple hue mask, including enclosed background gaps; all non-purple content + 2px conservative edge guard protected',protected_pixels=int(protected.sum()),protected_changed_pixels=int((diff&protected).sum()),safe_background_pixels=int(safe.sum()),background_changed_pixels=int((diff&safe).sum()),safe_background_unique_colors=int(len(np.unique(flat[safe],axis=0))),edge_guard_note='2px boundary guard retains original RGB to avoid modifying character antialias pixels; this guard is intentionally excluded from safe background fill')
assert bg_audit['protected_changed_pixels']==0 and bg_audit['safe_background_unique_colors']==1
(O/'background-audit.json').write_text(json.dumps(bg_audit,indent=2))
# A conservative binary extraction. Original RGB is unchanged, including edge guards.
fg=ndi.binary_dilation(core,iterations=1)
def polygon(points):
 im=Image.new('1',(w,h));ImageDraw.Draw(im).polygon(points,fill=1);return np.array(im,dtype=bool)
shin_region=polygon([(208,942),(254,953),(312,982),(360,1010),(358,1337),(224,1337)])
foot_region=polygon([(222,1337),(355,1337),(335,1351),(340,1386),(356,1425),(358,1496),(112,1500),(112,1400),(213,1378)])
thigh_region=polygon([(204,835),(444,835),(484,839),(699,879),(709,1011),(360,1011),(312,982),(254,953),(208,942)])
claims=np.full((h,w),-1,np.int8)
for i,mask in enumerate([foot_region,shin_region,thigh_region]):claims[fg&mask&(claims<0)]=i
claims[fg&(claims<0)]=3
# The 27px cuff-edge fragment belongs to the trouser hem, not the ankle/shoe.
fl,fn=ndi.label(claims==0)
fs=np.bincount(fl.ravel());small=(fs<100);small[0]=False
claims[small[fl]]=1
names=['foot_r','shin_r','thigh_r','static_body']
layers={}
for i,name in enumerate(names):
 rgba=np.zeros((h,w,4),np.uint8);rgba[:,:,:3]=a;rgba[:,:,3]=((claims==i)*255).astype('uint8');layers[name]=rgba
 Image.fromarray(rgba).save(O/'materials'/f'{name}_base.png')
audit=dict(method='exclusive original-pixel claims, original RGB retained',foreground_pixels=int(fg.sum()),owned_pixels=[dict(name=n,pixels=int((claims==i).sum())) for i,n in enumerate(names)],unclaimed_foreground_pixels=int((fg&(claims<0)).sum()),multiply_owned_original_pixels=0,canvas_padding_left=384,original_canvas=[w,h],planned_psd_canvas=[1536,1536],stage='base separation only; extensions and preflight pending')
(O/'claim-audit.json').write_text(json.dumps(audit,indent=2))
def sheet(layers,path):
 cw,ch=360,600;out=Image.new('RGB',(cw*3,ch*len(layers)),(245,245,245));d=ImageDraw.Draw(out)
 for row,(name,rgba) in enumerate(layers.items()):
  bbox=Image.fromarray(rgba[:,:,3]).getbbox();x0,y0,x1,y1=bbox
  piece=Image.fromarray(rgba).crop((max(0,x0-8),max(0,y0-8),min(w,x1+8),min(h,y1+8)))
  piece.thumbnail((cw-30,ch-55))
  for col,back in enumerate(['checker','white','black']):
   bg=Image.new('RGB',(cw,ch-35),'white' if back!='black' else 'black')
   if back=='checker':
    bd=ImageDraw.Draw(bg)
    for yy in range(0,ch-35,16):
     for xx in range(0,cw,16):bd.rectangle((xx,yy,xx+15,yy+15),fill=(204,204,204) if (xx//16+yy//16)%2 else (245,245,245))
   bg.paste(piece,((cw-piece.width)//2,(ch-35-piece.height)//2),piece)
   out.paste(bg,(col*cw,row*ch+35));d.text((col*cw+10,row*ch+10),name+' / '+back,fill='black')
 out.save(path)
sheet(layers,O/'inspection/base-contact-sheet-r2.png')
np.savez_compressed(O/'materials/base-claims.npz',claims=claims,foreground=fg,original=a)
print(json.dumps(bg_audit));print(json.dumps(audit))
