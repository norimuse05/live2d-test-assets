import sys,json,hashlib,math
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
from psd_tools import PSDImage
O=Path(r'C:\live2d-test\full-body-results/phase1');M=O/'materials';M.mkdir(parents=True,exist_ok=True)
for d in ['inspection','source-a','art-inputs','backups']:(O/d).mkdir(exist_ok=True)
SOURCE=Path(r'C:\live2d-test\assets\reports\trial-b-side-r2\reference-front-used.png');im=Image.open(SOURCE).convert('RGB');a=np.array(im);h,w=a.shape[:2];yy,xx=np.mgrid[:h,:w]
r,g,b=a.astype('int16').transpose(2,0,1);purple=(b-np.maximum(r,g)>12)&(g<r+8);core=~purple
# Purple background varies in brightness. Retain the connected character,
# rather than interpreting the darker background streaks as separate parts.
labs,_=ndi.label(core);sizes=np.bincount(labs.ravel());sizes[0]=0;core=labs==int(sizes.argmax());fg=ndi.binary_dilation(core,iterations=1)
Image.fromarray((fg*255).astype('uint8')).save(M/'original-foreground-mask.png')
names=[];claims=np.full((h,w),-1,np.int16)
def own(name,mask):
 if name not in names:names.append(name)
 claims[mask&fg&(claims<0)]=names.index(name)
def poly(points):
 p=Image.new('1',(w,h));ImageDraw.Draw(p).polygon(points,fill=1);return np.array(p,dtype=bool)
def full(layer):
 x=Image.new('RGBA',(w,h));x.paste(layer.topil(),layer.offset);return np.array(x)
A=PSDImage.open(r'C:\live2d-test\handoff\archive\trial-a-v3-78fa1368450a\trial-a-v3-package\trial-a-v3\secchan_trialA_v3_manuscript.psd')
adopt={(l.name if l.name.endswith('_ext') else l.name+'_base'):full(l) for l in A if l.kind=='pixel'}
for n,p in adopt.items():Image.fromarray(p).save(O/'source-a'/(n+'.png'))
for n in ['hand_r_base','forearm_r_base','upperarm_r_base']:
 assert n in adopt,n;own(n[:-5],adopt[n][:,:,3]>=128)
# Character left uses the original blue-band-side drawing, never mirrored RGB.
own('hand_l',poly([(775,888),(836,885),(861,939),(855,1019),(826,1070),(791,1061),(766,1010),(770,940)]))
own('forearm_l',poly([(699,635),(787,629),(817,728),(818,787),(838,900),(773,902),(744,823),(728,786),(697,704)]))
own('upperarm_l',poly([(648,428),(714,428),(742,470),(762,552),(764,598),(786,650),(762,698),(708,689),(680,621),(656,557),(646,499)]))
# Band RGB and its edge belong to forearms, including any initially hand-owned edge.
for side,band in [('r',(xx<300)&(yy>840)&(yy<920)&(r>120)&(r>g*1.3)&(r>b*1.3)),('l',(xx>730)&(yy>840)&(yy<920)&(b>130)&(b>r+50)&(g>r+10))]:
 mask=ndi.binary_dilation(band,iterations=3)&fg
 if 'forearm_'+side not in names:names.append('forearm_'+side)
 claims[mask]=names.index('forearm_'+side)
# Glasses: narrow dark frame paths, excluding pupils/lashes inside the lenses.
luma=a.astype(float).mean(axis=2)
ringr=np.abs(((xx-461.5)/35.8)**2+((yy-203.5)/27.0)**2-1)<.24
ringl=np.abs(((xx-555.5)/35.5)**2+((yy-203.0)/27.0)**2-1)<.24
bridge=poly([(493,196),(522,194),(526,204),(492,207)])
temples=poly([(410,194),(430,194),(432,204),(410,204)])|poly([(583,194),(606,194),(607,204),(583,204)])
pads=poly([(491,200),(501,200),(501,214),(488,217),(487,211)])|poly([(517,200),(524,200),(530,213),(526,217),(518,214)])
own('glasses',(ringr|ringl|bridge|temples|pads)&(yy<243))
browcolor=(a.max(axis=2).astype(int)-a.min(axis=2).astype(int)<60)&(luma<225)
own('brow_r',poly([(435,149),(464,147),(485,157),(482,166),(448,162),(433,165)])&browcolor)
own('brow_l',poly([(529,147),(552,147),(574,155),(580,165),(556,161),(532,162)])&browcolor)
# Eye claim order: lids, iris, sclera. Any underlay is new same-part paint later.
for side,cx in [('r',460),('l',550)]:
 dx=(xx-cx)/27.;uy=185+15*np.minimum(1,np.abs(dx))**1.8;ly=204-4*np.minimum(1,np.abs(dx))**1.5
 upper=(np.abs(xx-cx)<=29)&(yy>=uy-4)&(yy<=uy+2)
 lower=(np.abs(xx-cx)<=27)&(np.abs(yy-ly)<=1.5)
 own('eyelid_upper_'+side,upper&(luma<220))
 own('eyelid_lower_'+side,lower&(luma<220))
 iris=((xx-(cx+4))/11.0)**2+((yy-196)/10.0)**2<=1
 own('iris_'+side,iris)
 eye=poly([(cx-27,199),(cx-17,192),(cx,189),(cx+16,192),(cx+25,200),(cx+12,207),(cx-10,207)])
 # Dark canthi and residual lash pixels are eyelid material, not sclera.
 residual_dark=eye&(luma<155)&(claims<0)
 claims[residual_dark&fg]=names.index('eyelid_upper_'+side)
 own('eye_white_'+side,eye)
 # Include the eyelid crease and anti-aliasing surround in its own feature.
 patch=poly([(cx-29,200),(cx-24,183),(cx-12,176),(cx+9,177),(cx+23,185),(cx+29,201),(cx+21,210),(cx-19,210)])
 available=patch&fg&(claims<0)
 claims[available]=names.index('eyelid_upper_'+side)
own('nose',poly([(496,234),(518,234),(525,249),(518,253),(497,253),(490,249)]))
mouth=poly([(473,270),(491,274),(511,276),(531,273),(546,268),(548,281),(530,288),(491,287),(473,280)])
own('mouth_upper',mouth&(yy<=279));own('mouth_lower',mouth&(yy>279))
# Visible face contour under bangs and side hair.
face=poly([(452,150),(485,140),(517,121),(541,96),(558,103),(576,130),(590,158),(600,200),(593,250),(579,285),(551,316),(520,333),(494,333),(462,316),(440,290),(424,255),(416,220),(416,190),(425,162)])
earr=poly([(393,215),(407,213),(423,228),(434,258),(423,276),(405,272),(393,252),(389,231)])
earl=poly([(598,212),(616,215),(625,232),(616,259),(603,275),(588,269),(590,241)])
skin=(r>175)&(g>100)&(r>g+10)&(g>b+5)
earskin=(r>100)&(r>g+8)&(g>b+5)
own('ear_r',earr&ndi.binary_dilation(earskin,iterations=2));own('ear_l',earl&ndi.binary_dilation(earskin,iterations=2))
face_surface=ndi.binary_fill_holes(ndi.binary_dilation(skin&ndi.binary_dilation(face,iterations=4),iterations=2))&ndi.binary_dilation(face,iterations=4)&(yy<336)
own('face',face_surface)
own('hair_back',(yy>=238)&(yy<310)&(xx>=380)&(xx<=630))
own('hair_front',(yy<260)&(xx>345)&(xx<660))
own('neck',poly([(459,319),(559,319),(579,365),(583,396),(552,415),(477,415),(436,393),(440,357)])&ndi.binary_dilation(skin,iterations=2))
# Shirt owns blue fabric; the garment's dark front-edge stays with cardigan fronts.
shirt=(yy>=390)&(yy<=804)&(xx>=415)&(xx<=590)&(b>g+4)&(g>r+12)
own('shirt',shirt)
green=(g>r+8)&(g>b+12)
cardigan=ndi.binary_dilation(green&(yy>=347)&(yy<=840)&(xx>=290)&(xx<=710),iterations=2)
own('cardigan_front_r',cardigan&(xx<512))
own('cardigan_front_l',cardigan&(xx>=512))
# Pelvis is the waistband/crotch support, thighs claim the rounded front masses.
pelvis=poly([(301,802),(705,802),(710,847),(660,824),(596,829),(551,861),(524,906),(516,958),(479,967),(478,906),(450,867),(409,840),(354,823),(306,847)])
own('pelvis',pelvis)
own('foot_r',(yy>=1337)&(xx<512));own('foot_l',(yy>=1337)&(xx>=512))
own('shin_r',(yy>=1005)&(yy<1337)&(xx<512));own('shin_l',(yy>=1005)&(yy<1337)&(xx>=512))
own('thigh_r',(yy>=800)&(yy<1005)&(xx<512));own('thigh_l',(yy>=800)&(yy<1005)&(xx>=512))
# Preserve and flag every unclaimed original pixel instead of silently discarding it.
unclaimed=fg&(claims<0)
own('UNASSIGNED_REVIEW',unclaimed)
# Anti-alias fringes and small hem fragments must not seed extensions in a
# different body region. Reassign them to the nearest main body component.
body_names=[n for n in names if n not in ['UNASSIGNED_REVIEW'] and n.split('_')[0] in ['hand','forearm','upperarm','neck','shirt','cardigan','pelvis','foot','shin','thigh']]
anchors=np.full_like(claims,-1);fragments=np.zeros_like(fg)
for n in body_names:
 i=names.index(n);mask=claims==i;lab,_=ndi.label(mask);sizes=np.bincount(lab.ravel());sizes[0]=0
 main=lab==int(sizes.argmax());anchors[main]=i;fragments|=mask&~main
_,idx=ndi.distance_transform_edt(anchors<0,return_indices=True)
claims[fragments]=anchors[idx[0][fragments],idx[1][fragments]]
layers={}
for i,n in enumerate(names):
 p=np.zeros((h,w,4),np.uint8);p[:,:,:3]=a;p[:,:,3]=(claims==i)*255;Image.fromarray(p).save(M/(n+'_base.png'));layers[n]=p
np.savez_compressed(M/'exclusive-claims.npz',claims=claims,names=np.array(names),original=a,foreground=fg,face_surface=face_surface)
info=[]
for i,n in enumerate(names):
 mask=claims==i;lab,num=ndi.label(mask);sz=np.bincount(lab.ravel())[1:];holes=ndi.binary_fill_holes(mask)&~mask
 info.append(dict(name=n,original_pixels=int(mask.sum()),components=int(num),small_components_under20_px=[int(v) for v in sz if v<20],closed_hole_pixels=int(holes.sum())))
audit=dict(width=w,height=h,master_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),foreground_pixels=int(fg.sum()),original_pixels_owned_once=int((claims>=0).sum()),unassigned_pixels=int(unclaimed.sum()),multiply_owned_original_pixels=0,base_rgb_modified_pixels=0,stage='DRAFT BASE CLAIMS: not yet suitable for rig; extensions, validation and corrections pending',names=names,layers=info)
(O/'base-claim-audit.json').write_text(json.dumps(audit,indent=2))
# Source coordinate grid for exact feature separation QA.
crop=im.crop((350,0,660,350)).resize((930,1050));d=ImageDraw.Draw(crop)
for x in range(350,661,25):
 px=(x-350)*3;d.line((px,0,px,1050),fill=(150,90,90),width=1);d.text((px+2,2),str(x),fill=(150,0,0))
for y in range(0,351,25):
 py=y*3;d.line((0,py,930,py),fill=(150,90,90),width=1);d.text((2,py+2),str(y),fill=(150,0,0))
crop.save(O/'inspection/source-face-grid.png')
im.crop((375,85,630,345)).resize((1020,1040)).save(O/'art-inputs/face-edit.png')
print(json.dumps(dict(parts=len(names),unassigned_pixels=int(unclaimed.sum()),names=names)))
