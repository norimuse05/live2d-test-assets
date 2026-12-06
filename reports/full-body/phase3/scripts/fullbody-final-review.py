import sys,json,subprocess,hashlib,zipfile
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\full-body-r2-results');E=O/'evidence-final';rows=[]
for f in range(301):
 values=[]
 for label,folder in [('before','baseline-sequence-final'),('after','sequence-final')]:
  im=Image.open(O/'renders'/folder/f'frame_{f:03d}.png').convert('RGBA');a=np.array(im);mask=a[:,:,3]>=128;holes=ndi.binary_fill_holes(mask)&~mask;lab,num=ndi.label(holes);score=0;hits=[]
  for j,sl in enumerate(ndi.find_objects(lab),1):
   if not sl:continue
   size=int((lab[sl]==j).sum());bb=[sl[1].start,sl[0].start,sl[1].stop,sl[0].stop]
   # Shoulder cracks, distinct from the anatomical arm/head and chair windows.
   if size>=2 and bb[0]>=490 and bb[2]<=625 and bb[1]>=260 and bb[3]<=354:score+=size;hits.append(dict(pixels=size,bbox=bb))
  values.append(dict(stage=label,score=score,holes=hits))
 rows.append(dict(frame=f,before=values[0],after=values[1]))
worst=max(rows,key=lambda r:r['before']['score']);f=worst['frame'];sheet=Image.new('RGB',(1200,700),'white');d=ImageDraw.Draw(sheet)
for j,folder in enumerate(['baseline-sequence-final','sequence-final']):
 im=Image.open(O/'renders'/folder/f'frame_{f:03d}.png').convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);crop=bg.crop((490,250,625,390)).resize((540,560),Image.Resampling.NEAREST);sheet.paste(crop.convert('RGB'),(j*600+30,60));d.text((j*600+30,20),('BEFORE' if j==0 else 'AFTER')+f' / F{f:03d}',fill='black')
d.text((30,650),'Same frame number and same parameter values. White = real alpha background.',fill='black');sheet.save(E/'worst-before-after.png')
roundtrip=[]
for f1 in [0,90,159,177,252,300]:
 a=np.array(Image.open(O/'renders/sequence-final'/f'frame_{f1:03d}.png'));b=np.array(Image.open(O/'renders/reopened-final'/f'frame_{f1:03d}.png'));roundtrip.append(dict(frame=f1,changed_rgba_pixels=int(np.any(a!=b,axis=2).sum())))
checks=[]
for f1 in [0,90,159,177,252,300]:
 name='frame_000.png' if f1==0 else f'key_{f1}.png';a=np.array(Image.open(O/'renders/sequence-final'/f'frame_{f1:03d}.png'));b=np.array(Image.open(O/'renders/validated-checks'/name));checks.append(dict(frame=f1,changed_rgba_pixels=int(np.any(a!=b,axis=2).sum())))
loop=int(np.any(np.array(Image.open(O/'renders/sequence-final/frame_000.png'))!=np.array(Image.open(O/'renders/sequence-final/frame_300.png')),axis=2).sum())
assert all(r['changed_rgba_pixels']==0 for r in roundtrip+checks) and loop==0
report=dict(baseline_worst=worst,maximum_final_shoulder_crack_score=max(r['after']['score'] for r in rows),scope='Enclosed alpha holes with >=2 pixels entirely inside x490..625, y260..354 at896x896. Anatomical arm/head/chair windows excluded spatially; metric is a candidate, not a substitute for viewing.',reopened_model_comparisons=roundtrip,elbow_update_video_regression=checks,loop_endpoint_changed_rgba_pixels=loop,rows=rows)
(O/'visual-review-final.json').write_text(json.dumps(report,indent=2));print('WORST',worst,'FINAL MAX',report['maximum_final_shoulder_crack_score'],flush=True)
# Decode the actual encoded video to check frame count and temporal integrity.
ff=Path('tmp/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe').resolve();p=subprocess.Popen([str(ff),'-loglevel','error','-i',str(E/'secchan_fullbody_check_10sec.mp4'),'-vf','scale=480:270','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);count=0
while True:
 b=p.stdout.read(480*270*3)
 if not b:break
 assert len(b)==480*270*3;count+=1
assert p.wait()==0 and count==300,count
subprocess.run([str(ff),'-y','-loglevel','error','-i',str(E/'secchan_fullbody_check_10sec.mp4'),'-vf',f'select=eq(n\,{f})','-frames:v','1',str(E/'decoded-worst-frame.png')],check=True)
(O/'video-verification.json').write_text(json.dumps(dict(decoded_frames=count,fps=30,duration_seconds=count/30,width=1920,height=1080,codec='H.264',audio=False,decoded_review_frame=f,video_sha256=hashlib.sha256((E/'secchan_fullbody_check_10sec.mp4').read_bytes()).hexdigest()),indent=2))
# Package the CURRENT SDK, including the elbow correction, not the older draft.
with zipfile.ZipFile(E/'secchan_fullbody_sdk_validated.zip','w',zipfile.ZIP_DEFLATED) as z:
 for file in (O/'sdk-validated').rglob('*'):
  if file.is_file():z.write(file,file.relative_to(O/'sdk-validated'))
print('VIDEO DECODED',count,flush=True)
