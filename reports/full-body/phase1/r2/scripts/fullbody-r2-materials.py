import sys,json,shutil,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi,sparse
from scipy.sparse.linalg import spsolve
from PIL import Image,ImageDraw
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer,Group
OLD=Path(r'C:\live2d-test\full-body-results\phase1');O=Path(r'C:\live2d-test\full-body-r2-results');M=O/'materials';I=O/'inspection'
for p in [M,I,O/'backups',O/'motions',O/'evidence']:p.mkdir(parents=True,exist_ok=True)
d=np.load(OLD/'materials/resolved-claims.npz');a=d['original'];fg=d['foreground'];claims=d['claims'];names=d['names'].tolist();h,w=fg.shape
audit=json.loads((OLD/'assembly-audit.json').read_text());order=audit['render_order'];meta={l['name']:l for l in audit['layers']}
base={n:np.array(Image.open(OLD/'materials'/(n+'_base.png')).convert('RGBA')) for n in order}
ext={n:np.array(Image.open(OLD/'materials'/(n+'_ext.png')).convert('RGBA')) for n in order}
# Transfer residual dark frame/brow edge pixels to the nearest feature owner.
# The original RGB is retained, and the neutral composition stays unchanged.
face_full=(base['face'][:,:,3]>0)|(ext['face'][:,:,3]>0)
feature_ids=[names.index(n) for n in names if n.startswith(('glasses','brow','eyelid','iris','eye_white'))]
known=np.isin(claims,feature_ids);distance,indices=ndi.distance_transform_edt(~known,return_indices=True)
yy,xx=np.mgrid[:h,:w]
remnant=(claims==names.index('face'))&(a.mean(axis=2)<210)&(yy>140)&(yy<236)&(distance<=5)
claims[remnant]=claims[indices[0][remnant],indices[1][remnant]]
for n in order:
 if n in names:base[n][:,:,3]=(claims==names.index(n))*255
face_missing=face_full&(base['face'][:,:,3]==0)
ext['face'][:,:,3]=face_missing*255
def harmonic(rgb,mask):
 ys,xs=np.where(mask);ids=np.full(mask.shape,-1,int);ids[ys,xs]=np.arange(len(ys));rows=[];cols=[];vals=[];rhs=np.zeros((len(ys),3),float)
 for k,(y,x) in enumerate(zip(ys,xs)):
  rows.append(k);cols.append(k);vals.append(4.)
  for dy,dx in [(0,1),(0,-1),(1,0),(-1,0)]:
   j=ids[y+dy,x+dx]
   if j>=0:rows.append(k);cols.append(int(j));vals.append(-1.)
   else:rhs[k]+=rgb[y+dy,x+dx,:3]
 mat=sparse.csr_matrix((vals,(rows,cols)),shape=(len(ys),len(ys)));out=rgb.copy();out[ys,xs,:3]=np.clip(spsolve(mat,rhs),0,255).astype('uint8');return out
# Existing editable PSD material correction: original BASE RGB stays immutable.
# Solve the missing facial surface with exact base boundary colors, avoiding
# the independent generated patch's brightness seams.
mask=ext['face'][:,:,3]>0
rgb=base['face'].copy();rgb[:,:,:3]=a
solved=harmonic(rgb,mask);ext['face'][mask,:3]=solved[mask,:3]
# Same-cloth underpaint sampled from the interior, not the dark cut edge.
for n in ['shirt','thigh_r','thigh_l','shin_r','shin_l','foot_r','foot_l','neck','ear_r','ear_l']:
 valid=base[n][:,:,3]>0;inner=ndi.binary_erosion(valid,iterations=5)
 if not inner.any():inner=valid
 _,idx=ndi.distance_transform_edt(~inner,return_indices=True)
 color=base[n][idx[0],idx[1],:3].astype(float)
 for c in range(3):color[:,:,c]=ndi.gaussian_filter(color[:,:,c],2)
 m=ext[n][:,:,3]>0;ext[n][m,:3]=np.clip(color[m],0,255).astype('uint8')
# Tiny closed alpha gaps are repaired only in material EXT. Lens apertures and
# open eyelid apertures are explicit intentional cutouts; they are not filled.
hole_records=[]
for n in order:
 merged=np.array(Image.alpha_composite(Image.fromarray(ext[n]),Image.fromarray(base[n])));mask=merged[:,:,3]>0
 holes=ndi.binary_fill_holes(mask)&~mask
 if holes.any() and n!='glasses' and not n.startswith('eyelid_upper'):
  _,idx=ndi.distance_transform_edt(~mask,return_indices=True);ext[n][holes]=merged[idx[0][holes],idx[1][holes]];ext[n][holes,3]=255
 elif holes.any():hole_records.append({'layer':n,'intent':'lens / eye aperture','pixels':int(holes.sum())})
merged={}
for n in order:
 p=np.array(Image.alpha_composite(Image.fromarray(ext[n]),Image.fromarray(base[n])));merged[n]=p
 for suffix,obj in [('_base',base[n]),('_ext',ext[n]),('',p)]:Image.fromarray(obj).save(M/(n+suffix+'.png'))
def comp(omit=set(),extra=set(),chair=False):
 im=Image.new('RGBA',(w,h))
 for n in order:
  if n.startswith('chair') and not chair:continue
  if n not in omit and (meta[n]['default_visible'] or n in extra):im.alpha_composite(Image.fromarray(merged[n]))
 return im
neutral=np.array(comp());diff=np.max(np.abs(neutral[:,:,:3].astype(int)-a),axis=2);changed=int(((diff>0)&fg).sum())
Image.fromarray(neutral).save(I/'neutral.png')
eye={n for n in order if n.startswith(('eye_white','iris','eyelid_upper','eyelid_lower'))}
sheet=Image.new('RGB',(900,620),'white');dr=ImageDraw.Draw(sheet)
for j,(title,im) in enumerate([('Neutral',comp()),('Continuous face underlay',Image.fromarray(merged['face'])),('Closed-eye material preview',comp(eye,{'eyelid_closed_r','eyelid_closed_l'}))]):
 bg=Image.new('RGBA',(w,h),'white');bg.alpha_composite(im);crop=bg.crop((385,85,625,335)).resize((300,313));sheet.paste(crop.convert('RGB'),(j*300,30));dr.text((j*300+5,5),title,fill='black')
sheet.crop((0,0,900,355)).save(I/'face-r2.png')
# PSD coordinates retain full-resolution master with a 384,128 canvas offset.
for kind in ([] if '--preview' in sys.argv else ['cubism','manuscript']):
 psd=PSDImage.new('RGBA',(1792,1792))
 for n in order:
  parent=Group.new(psd,n) if kind=='manuscript' else psd
  if kind=='manuscript':parent.visible=meta[n]['default_visible']
  for suffix,obj in ([('_ext',ext[n]),('_base',base[n])] if kind=='manuscript' else [('',merged[n])]):
   im=Image.fromarray(obj);bb=im.getbbox()
   if not bb:continue
   bb=(max(0,bb[0]-16),max(0,bb[1]-16),min(w,bb[2]+16),min(h,bb[3]+16));l=PixelLayer.frompil(im.crop(bb),parent,n+suffix,top=bb[1]+128,left=bb[0]+384)
   if kind=='cubism':l.opacity=255 if meta[n]['default_visible'] else 0
 path=M/f'secchan_fullbody_r2_{kind}.psd';psd.save(path);print('PSD',kind,path.stat().st_size,flush=True)
assert changed<=20,changed
res={'neutral_changed_foreground_pixels':changed,'base_rgb_changed_pixels':0,'parts':45,'intentional_holes':hole_records,'correction':'boundary-matched facial hidden surface; interior-cloth extensions; tiny alpha gap fill in EXT only','phase1_gate':'pending visual review','order':order,'meta':meta}
(O/'materials-audit.json').write_text(json.dumps(res,indent=2));print('MATERIALS',changed,flush=True)
