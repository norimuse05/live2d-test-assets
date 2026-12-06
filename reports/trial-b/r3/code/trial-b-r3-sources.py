import sys,json,math,zipfile,shutil,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ndi
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer,Group
O=Path(r'C:\live2d-test\trial-b-r3-results');M=O/'materials';E=O/'evidence';OLD=Path(r'C:\live2d-test\trial-b-r2-results/materials')
def add(parent,name,im,visible=True,opacity=255):
 box=im.getbbox()
 if not box:return None
 l=PixelLayer.frompil(im.crop(box),parent,name,top=box[1],left=box[0]+384);l.visible=visible;l.opacity=opacity;return l
def write_layers():
 psd=PSDImage.new('RGBA',(1536,1536))
 for n,file,opacity in [('static_body_final','static_body_final',255),('leg_r_bent','leg_r_original',255),('leg_r_mid','leg_r_mid',0),('leg_r_extended','leg_r_extended',0)]:add(psd,n,Image.open(M/(file+'.png')).convert('RGBA'),opacity=opacity)
 psd.save(M/'secchan_trialB_r3_cubism.psd')
 psd=PSDImage.new('RGBA',(1536,1536));sg=Group.new(psd,'STATIC_BODY_SOURCE')
 original=np.array(Image.open(OLD/'static_body_base.png').convert('RGBA'));final=np.array(Image.open(M/'static_body_final.png').convert('RGBA'));diff=np.any(original!=final,axis=2);base=original.copy();base[diff,3]=0;ext=final.copy();ext[~diff,3]=0
 add(sg,'static_body_base',Image.fromarray(base));add(sg,'static_body_ext_repaint',Image.fromarray(ext))
 ng=Group.new(psd,'RIGHT_LEG_ORIGINAL_BASE_EXT')
 for n in ['foot_r_ext','foot_r_base','shin_r_ext','shin_r_base','thigh_r_base']:add(ng,n,Image.open(OLD/(n+'.png')).convert('RGBA'))
 pg=Group.new(psd,'POSE_CLOTH_DRAWINGS_CANONICAL');pg.visible=False
 a=np.array(Image.open(M/'leg_r_original.png'))
 for n in ['mid','extended']:
  b=np.array(Image.open(M/('leg_r_'+n+'.png')));mask=np.any(a[:,:,:3]!=b[:,:,:3],axis=2)&(a[:,:,3]>0);patch=b.copy();patch[:,:,3]=mask.astype('uint8')*255;add(pg,'cloth_'+n+'_rgb_patch',Image.fromarray(patch))
 psd.save(M/'secchan_trialB_r3_manuscript.psd')
 audit=[]
 for p in [M/'secchan_trialB_r3_cubism.psd',M/'secchan_trialB_r3_manuscript.psd']:
  d=PSDImage.open(p);audit.append(dict(file=p.name,canvas=[d.width,d.height],layers=[dict(name=l.name,type=l.kind,visible=l.visible,opacity=l.opacity,bbox=list(l.bbox)) for l in d.descendants()],sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 (O/'psd-verification.json').write_text(json.dumps(audit,indent=2))
write_layers()
# Every final render material is shown alone on checker/white/black.
names=['leg_r_original','leg_r_mid','leg_r_extended','static_body_final'];cw,ch=300,500;out=Image.new('RGB',(cw*3,(ch+30)*len(names)),'white');draw=ImageDraw.Draw(out)
for row,n in enumerate(names):
 im=Image.open(M/(n+'.png')).convert('RGBA');im=im.crop(im.getbbox());im.thumbnail((cw-24,ch-20))
 for col,bgname in enumerate(['checker','white','black']):
  bg=Image.new('RGB',(cw,ch),'black' if bgname=='black' else 'white');d=ImageDraw.Draw(bg)
  if bgname=='checker':
   for y in range(0,ch,16):
    for x in range(0,cw,16):d.rectangle((x,y,x+15,y+15),fill=(205,205,205) if (x//16+y//16)%2 else (245,245,245))
  bg.paste(im,((cw-im.width)//2,(ch-im.height)//2),im);out.paste(bg,(col*cw,row*(ch+30)+30));draw.text((col*cw+8,row*(ch+30)+8),n+' / '+bgname,fill='black')
out.save(E/'source-contact-sheet.png')
# Front + side explanatory layout; front is explicitly a reference still.
font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',28);head=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',38)
layout=Image.new('RGB',(1920,1080),(248,248,244));d=ImageDraw.Draw(layout)
front=Image.open(r'C:\live2d-test\assets\reports\trial-b-side-r2\reference-front-used.png').convert('RGB');front.thumbnail((560,830));layout.paste(front,(100+(560-front.width)//2,140));side=Image.open(E/'encoded-frame-030.png').crop((510,90,1410,990));layout.paste(side,(900,100))
d.text((80,30),'レイアウト比較：正面＋側面の説明画面',font=head,fill=(30,30,30));d.text((120,990),'正面：参考静止画（未モデリング）',font=font,fill=(50,50,50));d.text((970,990),'側面：右膝伸展の試作B',font=font,fill=(50,50,50));layout.save(E/'front-plus-side-layout.png')
# Foot motion from rigid distal stations: quantify inter-key chord shortening.
rib=json.loads((O/'ribbon.json').read_text());keys=sorted(float(k) for k in rib['keyforms']);K=np.array([286.,930.]);p=np.array([296.,1356.]);ref=np.linalg.norm(p-K);radii=[]
for f in range(151):
 v=f/2 if f<=60 else 30 if f<=90 else (150-f)/2
 for a,b in zip(keys,keys[1:]):
  if a<=v<=b:
   t=(v-a)/(b-a)
   def r(k):
    th=math.radians(k*3);R=np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]]);return K+R@(p-K)
   radii.append(np.linalg.norm((1-t)*r(a)+t*r(b)-K));break
(O/'motion-path-audit.json').write_text(json.dumps(dict(distal_marker_source=p.tolist(),knee_axis=K.tolist(),nominal_radius_px=ref,min_interpolated_radius_px=min(radii),max_interpolated_radius_px=max(radii),max_chord_shortening_px=ref-min(radii),max_chord_shortening_percent=100*(ref-min(radii))/ref),indent=2))
with zipfile.ZipFile(E/'secchan_trialB_r3_sdk.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in (O/'sdk').rglob('*'):
  if p.is_file():z.write(p,p.relative_to(O/'sdk'))
with zipfile.ZipFile(E/'secchan_trialB_r3_editable.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in [M/'secchan_trialB_r3_cubism.psd',M/'secchan_trialB_r3_manuscript.psd',O/'secchan_trialB_r3_final.cmo3',O/'motions/secchan_trialB_r3_5sec_validated.can3']:
  z.write(p,p.relative_to(O))
 for p in (O/'backups').glob('*.cmo3'):z.write(p,p.relative_to(O))
print('PSD, CONTACTS, LAYOUT, PATH AUDIT AND ARCHIVES COMPLETE')
