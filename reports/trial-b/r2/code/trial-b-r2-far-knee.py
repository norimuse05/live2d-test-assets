import sys,json,shutil,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
OLD=Path(r'C:\live2d-test\trial-b-results');O=Path(r'C:\live2d-test\trial-b-r2-results');M=O/'materials';M.mkdir(parents=True,exist_ok=True)
for d in ['inspection','backups']:(O/d).mkdir(exist_ok=True)
for p in (OLD/'materials').glob('*.png'):shutil.copy2(p,M/p.name)
data=np.load(OLD/'materials/base-claims.npz');a=data['original'];claims=data['claims'];h,w=claims.shape
gen=np.array(Image.open(r'C:\live2d-test\assets\reports\trial-b\sources\farleg-reveal-generated.png').convert('RGB'))
gr,gg,gb=gen.astype('int16').transpose(2,0,1);gfg=~((gb-np.maximum(gr,gg)>14)&(gb>65)&(gr-gg>-8)&(gr-gg<42))
yy,xx=np.mgrid[:h,:w];mapped=np.clip(xx-64,0,w-1)
# A 30px lower knee reveal separates its bent contour from the foreground
# extended thigh; the static shin/ankle/shoe remain on their original baseline.
gy=np.clip(yy-30,0,h-1)
cap=gfg[gy,mapped]&(yy>=890)&(yy<1042)&(xx>=280)&(xx<600)&np.isin(claims,[1,2])
oldext=np.array(Image.open(M/'static_body_ext.png'));newext=oldext.copy();newext[cap,:3]=gen[gy,mapped][cap];newext[cap,3]=255
base=np.array(Image.open(M/'static_body_base.png'));merged=newext.copy();owned=base[:,:,3]>0;merged[owned]=base[owned]
# The previous source stopped at x<360, leaving a 1px gap before the original
# static shin at x361. Extend the SAME far-leg fabric over that missing column.
sm=merged[:,:,3]>=128;void=ndi.binary_fill_holes(sm)&~sm
join=void&(xx>=300)&(xx<420)&(yy>=1008)&(yy<1340)&~owned
for cy,cx in np.argwhere(join):
 newext[cy,cx,:3]=((merged[cy,cx-1,:3].astype('uint16')+merged[cy,cx+1,:3])/2).astype('uint8')
 newext[cy,cx,3]=255
merged=newext.copy();merged[owned]=base[owned]
Image.fromarray(newext).save(M/'static_body_ext.png');Image.fromarray(merged).save(M/'static_body.png')
# All new original-space pixels are hidden by the neutral near thigh/shin.
order=['thigh_r','shin_r','foot_r','static_body'];layers={n:Image.open(M/(n+'.png')).convert('RGBA') for n in order}
im=Image.new('RGBA',(w,h),(112,99,168,255))
for n in reversed(order):im=Image.alpha_composite(im,layers[n])
neutral=np.array(im.convert('RGB'));target=np.array(Image.open(OLD/'inspection/neutral-source-composite.png').convert('RGB'));changed=np.any(neutral!=target,axis=2)
assert not changed.any(),int(changed.sum())
im.save(O/'inspection/neutral-r2.png')
for target,names in [('secchan_trialB_r2_cubism',order),('secchan_trialB_r2_manuscript',['thigh_r_base','shin_r_base','shin_r_ext','foot_r_base','foot_r_ext','static_body_base','static_body_ext'])]:
 psd=PSDImage.new('RGBA',(1536,1536))
 for n in reversed(names):
  part=Image.open(M/(n+'.png'));box=part.getbbox()
  if box:PixelLayer.frompil(part.crop(box),psd,n,top=box[1],left=box[0]+384)
 psd.save(M/(target+'.psd'))
 loaded=PSDImage.open(M/(target+'.psd'));assert len(loaded)==len(names)
# Isolated far-leg and added-knee evidence, including the initially missing area.
cw,ch=380,700;out=Image.new('RGB',(cw*3,ch+32),'white');d=ImageDraw.Draw(out)
crop=(270,850,445,1505)
for col,(label,part) in enumerate([('Before: static far leg',np.array(Image.open(OLD/'materials/static_body.png'))),('After: static far knee + leg',merged),('Added knee only',np.dstack((gen[gy,mapped],cap.astype('uint8')*255)))]):
 pi=Image.fromarray(part).crop(crop);pi.thumbnail((cw-20,ch-20));bg=Image.new('RGB',(cw,ch),'white');bd=ImageDraw.Draw(bg)
 for y in range(0,ch,16):
  for x in range(0,cw,16):bd.rectangle((x,y,x+15,y+15),fill=(210,210,210) if (x//16+y//16)%2 else (245,245,245))
 bg.paste(pi,((cw-pi.width)//2,(ch-pi.height)//2),pi);out.paste(bg,(col*cw,32));d.text((col*cw+6,9),label,fill='black')
out.save(O/'inspection/far-knee-before-after.png')
audit=dict(change='restore previously omitted static far knee from same generated far-leg source; original near-leg textures untouched',added_knee_pixels=int(cap.sum()),same_far_leg_join_gap_filled_px=int(join.sum()),original_pixel_claims_changed=0,neutral_changed_pixels=int(changed.sum()),source_region_y=[890,1042],far_knee_reveal_offset_y=30,previous_reveal_start_y=1008,original_master_changed=False,remaining_defects='Existing near knee fold/cut appearance and far shoe seam are not corrected by this narrowly scoped change')
(O/'far-knee-source-audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit))
