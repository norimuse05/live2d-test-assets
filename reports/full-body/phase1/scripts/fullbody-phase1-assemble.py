import sys,json,math,shutil
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
O=Path(r'C:\live2d-test\full-body-results/phase1');M=O/'materials';D=O/'art-output';D.mkdir(exist_ok=True)
d=np.load(M/'exclusive-claims.npz');a=d['original'];fg=d['foreground'];claims=d['claims'].copy();names=d['names'].tolist();h,w=claims.shape;yy,xx=np.mgrid[:h,:w]
uid=names.index('UNASSIGNED_REVIEW');unknown=claims==uid;known=(claims>=0)&~unknown;dist,inds=ndi.distance_transform_edt(~known,return_indices=True)
assert dist[unknown].max()<=6,dist[unknown].max();claims[unknown]=claims[inds[0][unknown],inds[1][unknown]]
defaults={};base={};extensions={};merged={}
z={n:400 for n in names}
z.update(hair_back=580,neck=460,face=610,ear_r=600,ear_l=600,hair_front=680,glasses=660,brow_r=650,brow_l=650,nose=630,mouth_upper=635,mouth_lower=635,shirt=430,cardigan_front_r=450,cardigan_front_l=450,pelvis=400,thigh_r=390,thigh_l=390,shin_r=380,shin_l=380,foot_r=370,foot_l=370,upperarm_r=420,upperarm_l=420,forearm_r=410,forearm_l=410,hand_r=400,hand_l=400,axilla_wedge_r=390,axilla_wedge_l=390,cardigan_back=360)
for side in ['r','l']:
 for k,v in [('eye_white',620),('iris',630),('eyelid_upper',640),('eyelid_lower',641),('eyelid_closed',645)]:z[k+'_'+side]=v
ownerz=np.zeros((h,w),int)
for i,n in enumerate(names):ownerz[claims==i]=z[n]
def new(n):
 if n not in base:
  p=np.zeros((h,w,4),np.uint8);p[:,:,:3]=a
  if n in names:p[:,:,3]=(claims==names.index(n))*255
  base[n]=p;extensions[n]=np.zeros_like(p);defaults[n]=True
 return base[n]
for n in names:
 if n!='UNASSIGNED_REVIEW':new(n)
def ext(n,p,neutral_hidden=True):
 new(n);p=p.copy()
 if neutral_hidden:
  allowed=fg&((ownerz>z[n])|((claims==names.index(n)) if n in names else False));p[~allowed,3]=0
 # Keep the base pixels original. All extensions are behind their own base.
 extensions[n]=np.array(Image.alpha_composite(Image.fromarray(extensions[n]),Image.fromarray(p)))
def painted(mask,rgb):
 p=np.zeros((h,w,4),np.uint8);p[:,:,:3]=rgb;p[:,:,3]=mask.astype('uint8')*255;return p
def nearest(n,mask):
 src=base[n];valid=src[:,:,3]>0;_,idx=ndi.distance_transform_edt(~valid,return_indices=True);p=src[idx[0],idx[1]].copy();p[:,:,3]=mask*255;ext(n,p)
def poly(points):
 p=Image.new('1',(w,h));ImageDraw.Draw(p).polygon(points,fill=1);return np.array(p,dtype=bool)
# Adopt the authored fan cap and the independent wedge. Left is geometry/color
# mirrored only for new green fabric; original left artwork and blue band stay.
for n in ['upperarm_r','forearm_r','hand_r']:
 ext(n,np.array(Image.open(O/'source-a'/(n+'_ext.png')).convert('RGBA')))
for n in ['upperarm','forearm','hand']:
 p=np.array(Image.open(O/'source-a'/(n+'_r_ext.png')).convert('RGBA'))[:,::-1].copy();ext(n+'_l',p)
# Fill only enclosed same-hand under-band gaps in material preparation.
# No base pixel changes, and no paint or concealment is performed in the rig.
for n in ['hand_r','hand_l']:
 mask=(base[n][:,:,3]>0)|(extensions[n][:,:,3]>0)
 holes=ndi.binary_fill_holes(mask)&~mask
 bridge=ndi.binary_closing(mask,iterations=3)&~mask&(yy>=850)&(yy<=905)
 nearest(n,holes|bridge)
wedge=np.array(Image.open(O/'source-a/torso_edge_r_ext.png').convert('RGBA'));ext('axilla_wedge_r',wedge);ext('axilla_wedge_l',wedge[:,::-1].copy())
# Same-part underpaint for the trunk and local joint margins.
back=poly([(350,400),(435,360),(575,360),(660,400),(640,650),(685,790),(698,822),(302,822),(315,790),(367,650)])
ext('cardigan_back',painted(back,(188,220,136)))
for n,pixels in [('shirt',12),('neck',14),('ear_r',4),('ear_l',4),('thigh_r',12),('thigh_l',12),('shin_r',14),('shin_l',14),('foot_r',16),('foot_l',16)]:
 mask=ndi.binary_dilation(base[n][:,:,3]>0,iterations=pixels)&(base[n][:,:,3]==0);nearest(n,mask)
hairbridge=((xx-510)/114.)**2+((yy-228)/67.)**2<=1
ext('hair_back',painted(hairbridge,(207,205,199)))
# Hidden facial surface: take only new pixels behind the separated features.
genroot=Path(r'C:\Users\seita\.codex\generated_images\01a248e4-26dc-7d71-9fb9-b921eb64725b')
for key,filename in [('face_underlay','exec-09dd12f6-0934-4c26-a14f-2634d7613adb.png'),('face_expression','exec-0e96f5ee-7876-4839-a9d5-4abeb60ec60e.png')]:shutil.copy2(genroot/filename,D/(key+'.png'))
under=np.array(Image.open(D/'face_underlay.png').convert('RGB').resize((255,260),Image.Resampling.LANCZOS));expression=np.array(Image.open(D/'face_expression.png').convert('RGB').resize((255,260),Image.Resampling.LANCZOS))
surface=np.zeros((h,w,3),np.uint8);surface[85:345,375:630]=under
facemask=d['face_surface']&(ownerz>z['face'])&(base['face'][:,:,3]==0)
ext('face',painted(facemask,surface))
# White under-iris and iris under-lid paint stay within their own eye region.
for side in ['r','l']:
 ids=[names.index(k+'_'+side) for k in ['eyelid_upper','eyelid_lower','iris','eye_white']];eye=np.isin(claims,ids)
 ext('eye_white_'+side,painted(eye,(247,247,242)))
 iris=base['iris_'+side][:,:,3]>0;nearest('iris_'+side,ndi.binary_dilation(iris,iterations=3)&eye&~iris)
 # New closed eyelid: retain the main dark lash component, not lens frames.
 cx=460 if side=='r' else 550;local=np.zeros((h,w),bool);lum=expression.mean(axis=2);local[85:345,375:630]=lum<115
 region=(xx>=cx-29)&(xx<=cx+29)&(yy>=187)&(yy<=210);mask=local&region;lab,num=ndi.label(mask);sizes=np.bincount(lab.ravel());sizes[0]=0;mask=lab==int(sizes.argmax())
 mask=ndi.binary_dilation(mask,iterations=1)&region
 rgb=np.zeros((h,w,3),np.uint8);rgb[85:345,375:630]=expression
 name='eyelid_closed_'+side;z[name]=645;ext(name,painted(mask,rgb),False);defaults[name]=False
# Open mouth is newly authored material, inactive in the neutral composition.
mrgb=np.zeros((h,w,3),np.uint8);mrgb[85:345,375:630]=expression
er,eg,eb=mrgb.astype('int16').transpose(2,0,1);mregion=(xx>=470)&(xx<=550)&(yy>=268)&(yy<=302)
mmask=mregion&((mrgb.mean(axis=2)<160)|((er-eg)>60));lab,num=ndi.label(mmask);sizes=np.bincount(lab.ravel());sizes[0]=0;mmask=lab==int(sizes.argmax());mmask=ndi.binary_fill_holes(ndi.binary_dilation(mmask,iterations=1))&mregion
z['mouth_inside']=636;ext('mouth_inside',painted(mmask,mrgb),False);defaults['mouth_inside']=False
# Native vector chair parts, separate from character deformation.
chair_specs={
 'chair_back':('<rect x="320" y="650" width="385" height="315" rx="24" fill="#C9B697" stroke="#736B5A" stroke-width="3"/>',(320,650,705,965)),
 'chair_seat':('<rect x="290" y="950" width="440" height="26" rx="8" fill="#B39B76" stroke="#736B5A" stroke-width="3"/>',(290,950,730,976)),
 'chair_legs':('<path d="M330 976 L342 976 L342 1514 L330 1514Z M680 976 L692 976 L692 1514 L680 1514Z" fill="#A68E6B" stroke="#736B5A" stroke-width="3"/>',None)}
for n,(svg,box) in chair_specs.items():
 new(n);z[n]=100;pic=Image.new('RGBA',(w,h));draw=ImageDraw.Draw(pic)
 if box:draw.rounded_rectangle(box,radius=24 if n=='chair_back' else 8,fill='#C9B697' if n=='chair_back' else '#B39B76',outline='#736B5A',width=3)
 else:
  for rect in [(330,976,342,1514),(680,976,692,1514)]:draw.rectangle(rect,fill='#A68E6B',outline='#736B5A',width=3)
 extensions[n]=np.array(pic);(M/(n+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1536" viewBox="0 0 1024 1536">'+svg+'</svg>')
# Save raw base/ext and merged render materials; no empty layer is imported.
layers=[]
for n in base:
 p=np.array(Image.alpha_composite(Image.fromarray(extensions[n]),Image.fromarray(base[n])));merged[n]=p
 for kind,obj in [('base',base[n]),('ext',extensions[n]),('merged',p)]:Image.fromarray(obj).save(M/(n+('_'+kind if kind!='merged' else '')+'.png'))
 mask=p[:,:,3]>=128;lab,num=ndi.label(mask);sizes=np.bincount(lab.ravel())[1:];holes=ndi.binary_fill_holes(mask)&~mask
 layers.append(dict(name=n,z=z[n],default_visible=defaults[n],base_pixels=int((base[n][:,:,3]>0).sum()),extension_pixels=int((extensions[n][:,:,3]>0).sum()),components=int(num),components_pixels=sorted([int(v) for v in sizes],reverse=True),hole_pixels=int(holes.sum())))
order=sorted(base,key=lambda n:z[n]);canvas=Image.new('RGBA',(w,h))
for n in order:
 if defaults[n] and not n.startswith('chair_'):canvas=Image.alpha_composite(canvas,Image.fromarray(merged[n]))
out=np.array(canvas);delta=np.max(np.abs(out[:,:,:3].astype('int16')-a.astype('int16')),axis=2)
neutral=dict(foreground_changed_pixels=int(((delta>0)&fg).sum()),foreground_gt16_delta_pixels=int(((delta>16)&fg).sum()),foreground_max_delta=int(delta[fg].max()),background_opaque_pixels=int(((out[:,:,3]>0)&~fg).sum()))
bg=Image.new('RGBA',(w,h),(112,99,168,255));Image.alpha_composite(bg,canvas).save(O/'inspection/neutral-composite.png')
Image.fromarray(((delta>16)&fg).astype('uint8')*255).save(O/'inspection/neutral-difference.png')
for n in order:
 if defaults[n] and n.startswith('chair_'):pass
withchair=Image.new('RGBA',(w,h))
for n in order:
 if defaults[n]:withchair=Image.alpha_composite(withchair,Image.fromarray(merged[n]))
Image.alpha_composite(bg,withchair).save(O/'inspection/neutral-with-chair.png')
audit=dict(stage='ASSEMBLED DRAFT: manual single-layer inspection required',original_claim_pixels=int(fg.sum()),unassigned_before=int(unknown.sum()),max_unassigned_distance_to_known_part=float(dist[unknown].max()),unassigned_after=int(((claims<0)&fg).sum()),original_rgb_modified_pixels=0,multiply_owned_original_pixels=0,neutral=neutral,layers=layers,render_order=order,canvas=[1792,1792],master_offset=[384,128],independent_wedges=['axilla_wedge_r','axilla_wedge_l'],band_ownership='right red and left blue original bands assigned to forearms; no mirrored band RGB')
(O/'assembly-audit.json').write_text(json.dumps(audit,indent=2));np.savez_compressed(M/'resolved-claims.npz',claims=claims,names=np.array(names),original=a,foreground=fg)
print(json.dumps(dict(parts=len(base),neutral=neutral,layer_holes=[(l['name'],l['hole_pixels']) for l in layers if l['hole_pixels']],components=[(l['name'],l['components']) for l in layers if l['components']!=1])))
