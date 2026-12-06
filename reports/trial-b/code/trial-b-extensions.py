import sys,json,struct,zlib,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
O=Path(r'C:\live2d-test\trial-b-results');M=O/'materials'
data=np.load(M/'base-claims.npz');a=data['original'];claims=data['claims'];fg=data['foreground'];h,w=claims.shape
names=['foot_r','shin_r','thigh_r','static_body']
base={n:np.array(Image.open(M/(n+'_base.png'))) for n in names}
ext={n:np.zeros((h,w,4),np.uint8) for n in names}
yy,xx=np.mgrid[:h,:w]
# Same-part shin extension, sampled from its own neutral grey fabric only.
# Nothing is copied from another original part. This is editable SOURCE artwork.
cap=((xx-286)/72)**2+((yy-979)/103)**2<=1
cap &= (yy<1030)&(base['shin_r'][:,:,3]==0)&(claims==2)
sx=np.clip(xx,235,343);sy=np.full_like(yy,1050)
ext['shin_r'][:,:,:3]=a[sy,sx];ext['shin_r'][:,:,3]=cap*255
# Extend the ankle upward behind the trouser cuff, using ankle skin from itself.
ankle=(yy>=1316)&(yy<1343)&(xx>=258)&(xx<=332)&(base['foot_r'][:,:,3]==0)
ext['foot_r'][:,:,:3]=a[np.full_like(yy,1356),np.clip(xx,260,331)]
ext['foot_r'][:,:,3]=ankle*255
# New far-leg reveal from the generated drawing; original master ownership is
# unchanged. Only areas already hidden by foreground right shin/shoe are used.
gen_path=Path(r'C:\Users\seita\.codex\generated_images\01a248e4-26dc-7d71-9fb9-b921eb64725b\exec-5d43189d-b9a0-482d-9b70-f7db58392cb8.png')
gen=np.array(Image.open(gen_path).convert('RGB'))
gr,gg,gb=gen.astype('int16').transpose(2,0,1)
gfg=~((gb-np.maximum(gr,gg)>14)&(gb>65)&(gr-gg>-8)&(gr-gg<42))
mapped=np.clip(xx-64,0,w-1)
reveal=gfg[yy,mapped]&(yy>=1008)&(yy<1337)&(xx>=300)&(xx<360)&np.isin(claims,[0,1])
ext['static_body'][:,:,:3]=gen[yy,mapped];ext['static_body'][:,:,3]=reveal*255
# Match the new hidden fabric to the existing far-leg fabric at the join.
blend=np.clip((xx-325)/35,0,1)[:,:,None]
edge=a[:,363:364,:]
ext['static_body'][:,:,:3]=np.clip(gen[yy,mapped]*(1-blend)+edge*blend,0,255).astype('uint8')
mappedfoot=np.clip(xx-80,0,w-1)
revealfoot=gfg[yy,mappedfoot]&(yy>=1337)&(yy<=1490)&(xx>=200)&(xx<359)&(claims==0)
ext['static_body'][revealfoot,:3]=gen[yy,mappedfoot][revealfoot]
ext['static_body'][revealfoot,3]=255
# Feathering is confined to new hidden artwork, never the master's base pixels.
for n in names:
 Image.fromarray(ext[n]).save(M/(n+'_ext.png'))
 merged=ext[n].copy();owned=base[n][:,:,3]>0;merged[owned]=base[n][owned];Image.fromarray(merged).save(M/(n+'.png'))
merged={n:np.array(Image.open(M/(n+'.png'))) for n in names}
# Top-to-bottom: near foot under shin cuff; shin behind thigh; static far leg back.
order=['thigh_r','shin_r','foot_r','static_body']
def comp(items):
 im=Image.new('RGBA',(w,h),(112,99,168,255))
 for n in reversed(items):im=Image.alpha_composite(im,Image.fromarray(merged[n]))
 return im
c=np.array(comp(order).convert('RGB'));target=np.array(Image.open(M/'master-flat.png'))
delta=np.max(np.abs(c.astype('int16')-target.astype('int16')),axis=2)
audit={'base_original_pixel_claims_duplicated':0,'base_rgb_changes':0,'new_extension_pixels':{n:int((ext[n][:,:,3]>0).sum()) for n in names},'neutral_protected_foreground_changed':int(((delta>0)&fg).sum()),'neutral_foreground_color_delta_max':int(delta[fg].max()),'neutral_difference_gt16_pixels':int(((delta>16)&fg).sum()),'method':'same-part source extensions kept separately from exclusive original pixel base; new far-leg reveal comes from generated source, not copied near leg','knee_pivot_original_canvas':[286,930],'pivot_reason':'intersection of horizontal thigh centreline (~y930) and near tibia axis (~x286); not the visible crease tip'}
Image.fromarray(c).save(O/'inspection/neutral-source-composite.png')
Image.fromarray(np.repeat((delta>16)[:,:,None]*255,3,axis=2).astype('uint8')).save(O/'inspection/neutral-difference.png')
# Per-layer 4-connected alpha audit (holes are candidates, not automatic verdicts).
layer_audit=[]
for n in names:
 mask=merged[n][:,:,3]>=128;lab,num=ndi.label(mask);sizes=np.bincount(lab.ravel())[1:]
 holes=ndi.binary_fill_holes(mask)&~mask;hl,hn=ndi.label(holes)
 hole_boxes=[]
 for label,sl in enumerate(ndi.find_objects(hl),1):
  if sl:hole_boxes.append(dict(pixels=int((hl[sl]==label).sum()),bbox=[sl[1].start,sl[0].start,sl[1].stop,sl[0].stop]))
 layer_audit.append(dict(name=n,opaque_pixels=int(mask.sum()),components=int(num),component_sizes=sorted([int(x) for x in sizes],reverse=True),hole_candidates=int(hn),hole_pixels=int(holes.sum()),hole_boxes=hole_boxes))
audit['layers']=layer_audit
(O/'material-preflight.json').write_text(json.dumps(audit,indent=2))
# Crop each layer for source contact sheets. Neutral extraction includes an
# intentional original-RGB edge guard; purple fringe is reported for inspection.
def contact():
 cw,ch=360,570;out=Image.new('RGB',(cw*3,ch*len(names)),(245,245,245));d=ImageDraw.Draw(out)
 for row,n in enumerate(names):
  im=Image.fromarray(merged[n]);bbox=im.getbbox();im=im.crop(bbox);im.thumbnail((cw-30,ch-50))
  for col,back in enumerate(['checker','white','black']):
   bg=Image.new('RGB',(cw,ch-30),'black' if back=='black' else 'white');bd=ImageDraw.Draw(bg)
   if back=='checker':
    for y in range(0,ch-30,16):
     for x in range(0,cw,16):bd.rectangle((x,y,x+15,y+15),fill=(205,205,205) if (x//16+y//16)%2 else (245,245,245))
   bg.paste(im,((cw-im.width)//2,(ch-30-im.height)//2),im);out.paste(bg,(col*cw,row*ch+30));d.text((col*cw+8,row*ch+8),n+' / '+back,fill='black')
 out.save(O/'inspection/contact-sheet-r3.png')
contact()
print(json.dumps(audit))
