import sys,json,shutil
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\trial-b-r3-results');M=O/'materials';D=O/'art-output';D.mkdir(exist_ok=True)
G=Path(r'C:\Users\seita\.codex\generated_images\01a248e4-26dc-7d71-9fb9-b921eb64725b')
files={'mid':'exec-bffe764a-6f13-4fda-99f5-3f9ae93863a5.png','extended':'exec-85a4a841-e2a9-48e3-88b9-e8ec04eedf35.png','farshoe':'exec-ff221d34-8ae5-4488-8df9-7b5cd740ba2d.png'}
for k,n in files.items():shutil.copy2(G/n,D/(k+'.png'))
leg=np.array(Image.open(M/'leg_r_original.png').convert('RGBA'));h,w=leg.shape[:2];yy,xx=np.mgrid[:h,:w]
rib=json.loads((O/'ribbon.json').read_text());src=np.array(rib['source_positions']).reshape(-1,2)-[384,0];tris=np.array(rib['indices']).reshape(-1,3)
audits=[]
for name,v in [('mid',15.),('extended',30.)]:
 dst=np.array(rib['keyforms'][str(v)]).reshape(-1,2);mx=xx.astype(float)+384;my=yy.astype(float)
 for tri in tris:
  p=src[tri];q=dst[tri];l=max(0,int(np.floor(p[:,0].min())));r=min(w,int(np.ceil(p[:,0].max()))+1);t=max(0,int(np.floor(p[:,1].min())));b=min(h,int(np.ceil(p[:,1].max()))+1)
  if r<=l or b<=t:continue
  gy,gx=np.mgrid[t:b,l:r];d=p[1:]-p[0];det=d[0,0]*d[1,1]-d[0,1]*d[1,0];px=gx-p[0,0];py=gy-p[0,1]
  a=(px*d[1,1]-py*d[1,0])/det;c=(d[0,0]*py-d[0,1]*px)/det;inside=(a>=-1e-6)&(c>=-1e-6)&(a+c<=1+1e-6)
  tx=q[0,0]+a*(q[1,0]-q[0,0])+c*(q[2,0]-q[0,0]);ty=q[0,1]+a*(q[1,1]-q[0,1])+c*(q[2,1]-q[0,1])
  mx[t:b,l:r][inside]=tx[inside];my[t:b,l:r][inside]=ty[inside]
 gen=np.array(Image.open(D/(name+'.png')).convert('RGB').resize((1140,760),Image.Resampling.LANCZOS))
 dx=(mx-430)*2;dy=(my-780)*2
 rgb=np.stack([ndi.map_coordinates(gen[:,:,k].astype(float),[dy,dx],order=1,mode='nearest') for k in range(3)],axis=2)
 radius=np.sqrt(((xx-300)/175)**2+((yy-970)/175)**2)
 blend=np.clip((1-radius)/.30,0,1);blend=blend*blend*(3-2*blend)
 # Source silhouette stays exact; edited RGB is confined inside the trouser cloth.
 distance=ndi.distance_transform_edt(leg[:,:,3]>0);blend*=np.clip((distance-1.5)/2,0,1)
 blend*=((dx>=8)&(dx<1132)&(dy>=8)&(dy<752))
 out=leg.copy();out[:,:,:3]=np.clip(leg[:,:,:3]*(1-blend[:,:,None])+rgb*blend[:,:,None],0,255).astype('uint8')
 Image.fromarray(out).save(M/('leg_r_'+name+'.png'))
 # The current Cubism material has a 16px transparent rim around the PSD bbox.
 box=Image.open(M/'leg_r_original.png').getbbox();box=(max(0,box[0]-16),max(0,box[1]-16),min(w,box[2]+16),min(h,box[3]+16))
 Image.fromarray(out).crop(box).save(M/('leg_r_'+name+'_material.png'))
 audits.append(dict(name=name,changed_rgb_pixels=int(np.any(out[:,:,:3]!=leg[:,:,:3],axis=2).sum()),changed_alpha_pixels=int(np.any(out[:,:,3:]!=leg[:,:,3:],axis=2).sum()),material_bbox=list(box)))
# Rebuild the shoe source as one coherent drawing, preserving the rest of the body.
body=np.array(Image.open(M/'static_body.png').convert('RGBA'));shoe=Image.open(D/'farshoe.png').convert('RGB').resize((270,190),Image.Resampling.LANCZOS);sa=np.array(shoe)
nearwhite=(sa.min(axis=2)>220)&((sa.max(axis=2)-sa.min(axis=2))<24)
seed=np.zeros((190,270),bool);seed[0]=nearwhite[0];seed[-1]=nearwhite[-1];seed[:,0]=nearwhite[:,0];seed[:,-1]=nearwhite[:,-1]
bg=ndi.binary_propagation(seed,mask=nearwhite);mask=ndi.binary_fill_holes(~bg)
rgba=np.dstack((sa,mask.astype('uint8')*255));patch=body[1320:1510,185:455].copy();wt=np.clip((np.arange(190)[:,None]-25)/20,0,1)[:,:,None]
patch=np.rint(patch*(1-wt)+rgba*wt).astype('uint8');clean=body.copy();clean[1320:1510,185:455]=patch
Image.fromarray(clean).save(M/'static_body_clean_shoe.png')
box=Image.fromarray(body).getbbox();box=(max(0,box[0]-16),max(0,box[1]-16),min(w,box[2]+16),min(h,box[3]+16));Image.fromarray(clean).crop(box).save(M/'static_body_clean_material.png')
(O/'art-projection-audit.json').write_text(json.dumps(dict(poses=audits,body_shoe_changed_pixels=int(np.any(body!=clean,axis=2).sum()),background_master_file_changed=False),indent=2))
# White-background material proofs, each source displayed independently.
images=[('Bent original',Image.fromarray(leg)),('Mid drawing',Image.open(M/'leg_r_mid.png')),('Extended drawing',Image.open(M/'leg_r_extended.png')),('Static shoe cleanup',Image.fromarray(clean))]
sheet=Image.new('RGB',(1200,500),'white');dd=ImageDraw.Draw(sheet)
for i,(label,im) in enumerate(images):
 im=im.crop(im.getbbox());im.thumbnail((290,460));bg=Image.new('RGBA',im.size,(248,248,244,255));im=Image.alpha_composite(bg,im).convert('RGB');sheet.paste(im,(i*300+(300-im.width)//2,35));dd.text((i*300+8,10),label,fill='black')
sheet.save(O/'inspection/art-material-proofs.png')
print(json.dumps(audits))
