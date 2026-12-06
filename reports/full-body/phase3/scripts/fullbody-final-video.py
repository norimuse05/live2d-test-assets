import sys,json,math,subprocess,hashlib,zipfile
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ndi
O=Path(r'C:\live2d-test\full-body-r2-results');E=O/'evidence-final';E.mkdir(exist_ok=True)
FF=Path('tmp/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe').resolve()
font=lambda n:ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',n)
F=font(44);S=font(30);SM=font(22);B=font(54)
cmd=[str(FF),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(E/'secchan_fullbody_check_10sec.mp4')]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE);stats=[];poster_frames=[0,18,75,90,159,177,240,252,283,299]
for f in range(301):
 raw=Image.open(O/'renders/sequence'/f'frame_{f:03d}.png').convert('RGBA');a=np.array(raw);mask=a[:,:,3]>=128;holes=ndi.binary_fill_holes(mask)&~mask;lab,num=ndi.label(holes);items=[]
 for j,sl in enumerate(ndi.find_objects(lab),1):
  if not sl:continue
  size=int((lab[sl]==j).sum());items.append(dict(pixels=size,bbox=[sl[1].start,sl[0].start,sl[1].stop,sl[0].stop]))
 lab,num=ndi.label(mask);sz=np.bincount(lab.ravel())[1:];ys,xs=np.where(mask)
 stats.append(dict(frame=f,closed_alpha_holes=items,opaque_components_over25=int((sz>=25).sum()),opaque_bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]))
 if f==300:continue
 im=Image.new('RGB',(1920,1080),'#F8F6F0');d=ImageDraw.Draw(im);d.line((300,968,1640,968),fill='#D8D3C6',width=3);d.ellipse((800,947,1120,981),fill='#E7E1D5')
 tile=raw.resize((1004,1004),Image.Resampling.LANCZOS);im.paste(tile,(458,38),tile)
 d.text((55,35),'セッちゃんのイス体操',font=F,fill='#30463C');d.text((58,100),'全身モデル・動作確認',font=S,fill='#67766B')
 if f<54:title='こんにちは';color='#475E50'
 elif f<141:title='右腕（赤）';color='#A84235'
 elif f<216:title='左腕（青）';color='#345EAF'
 else:title='両腕';color='#475E50'
 d.text((62,230),title,font=B,fill=color)
 d.text((60,1015),'呼吸・まばたき・口の開閉を同時確認',font=SM,fill='#6D756F');d.text((1700,1015),f'{f/30:04.1f} 秒',font=SM,fill='#6D756F')
 p.stdin.write(im.tobytes())
 if f in poster_frames:im.save(E/f'video-frame-{f:03d}.png')
 if f%60==0:print('VIDEO',f,flush=True)
p.stdin.close();err=p.stderr.read().decode(errors='replace');rc=p.wait();assert rc==0,err
(O/'raster-all-frame-audit-final.json').write_text(json.dumps(dict(frames=len(stats),resolution=[896,896],alpha_threshold=128,rows=stats),indent=2))
# Full-frame contact sheets every ten frames, including the final return.
files=[O/'renders/sequence'/f'frame_{f:03d}.png' for f in range(0,301,10)]
for start in range(0,len(files),6):
 sheet=Image.new('RGB',(960,680),'#F8F6F0');dr=ImageDraw.Draw(sheet)
 for j,file in enumerate(files[start:start+6]):
  im=Image.open(file).convert('RGBA');im.thumbnail((320,320));sheet.paste(im,(j%3*320,j//3*340+20),im);dr.text((j%3*320+8,j//3*340),file.stem,fill='black')
 sheet.save(E/f'sequence-contact-{start//6+1:02}.png')
files=sorted((O/'renders/parameter-extremes').glob('*.png'))
for start in range(0,len(files),6):
 sheet=Image.new('RGB',(960,680),'#F8F6F0');dr=ImageDraw.Draw(sheet)
 for j,file in enumerate(files[start:start+6]):
  im=Image.open(file).convert('RGBA');im.thumbnail((320,320));sheet.paste(im,(j%3*320,j//3*340+20),im);dr.text((j%3*320+8,j//3*340),file.stem,fill='black')
 sheet.save(E/f'parameter-contact-{start//6+1:02}.png')
# Normalize only redundant terminal hold keys in native exports.
normalization=[]
for file in sorted((O/'sdk-r3').glob('*.motion3.json')):
 d=json.loads(file.read_text());end=10 if 'check' in file.name else 5;removed=0
 for curve in d['Curves']:
  seg=curve['Segments'];assert all(seg[k]==0 for k in range(2,len(seg),3)),file
  while len(seg)>=5 and seg[-2]>end:
   assert abs(seg[-1]-seg[-4])<1e-6,(file,seg[-6:]);seg=seg[:-3];removed+=1
  curve['Segments']=seg
 d['Meta']['Duration']=float(end);d['Meta']['TotalSegmentCount']-=removed;d['Meta']['TotalPointCount']-=removed;file.write_text(json.dumps(d,indent=2))
 normalization.append(dict(file=file.name,removed_redundant_terminal_holds=removed,duration=end))
modelpath=O/'sdk-r3/secchan_fullbody.model3.json';model=json.loads(modelpath.read_text());model['FileReferences']['Motions']={'Check':[{'File':'secchan_fullbody_check.motion3.json','FadeInTime':0,'FadeOutTime':0}],'Tests':[{'File':p.name,'FadeInTime':0,'FadeOutTime':0} for p in sorted((O/'sdk-r3').glob('test_*.motion3.json'))]};modelpath.write_text(json.dumps(model,indent=2))
refs=model['FileReferences'];paths=[refs['Moc']]+refs['Textures']+[r['File'] for v in refs['Motions'].values() for r in v]+([refs['DisplayInfo']] if 'DisplayInfo' in refs else [])
for name in paths:assert (O/'sdk-r3'/name).is_file(),name
assert (O/'sdk-r3'/refs['Moc']).read_bytes()[:4]==b'MOC3'
(O/'sdk-verification-final.json').write_text(json.dumps(dict(native_sdk_export=True,moc_header='MOC3',references_resolve=True,normalization=normalization,independent_sdk_runtime_playback=False),indent=2))
with zipfile.ZipFile(E/'secchan_fullbody_sdk.zip','w',zipfile.ZIP_DEFLATED) as z:
 for file in (O/'sdk-r3').rglob('*'):
  if file.is_file():z.write(file,file.relative_to(O/'sdk-r3'))
print('VIDEO COMPLETE', (E/'secchan_fullbody_check_10sec.mp4').stat().st_size,flush=True)
