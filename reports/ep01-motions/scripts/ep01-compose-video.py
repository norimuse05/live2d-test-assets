import sys,json,subprocess,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\ep01-results');V=O/'video';V.mkdir(exist_ok=True);C=V/'composed';C.mkdir(exist_ok=True)
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',42)
index=json.loads((O/'motions/index.json').read_text());rows=json.loads((O/'audit/all-frame-map.json').read_text());lookup={};modelshas={m:hashlib.sha256((O/('secchan_ep01_'+m+'.cmo3')).read_bytes()).hexdigest() for m in ['front','right','left']}
for model in ['front','right','left']:
 lookup.update({(model,p['name']):p['image'] for p in json.loads((O/'audit'/(model+'-unique-poses.json')).read_text())})
allpaths=[];segments=[]
for seg in index:
 images=[]
 for row in rows:
  if row['segment']!=seg['name'] or row['endpoint']:continue
  key=seg['name']+'_'+row['pose'];root=C/(row['model']+'_'+modelshas[row['model']][:12]);root.mkdir(exist_ok=True);path=root/(key+'.png')
  if not path.exists():
   im=Image.open(lookup[row['model'],row['pose']]).convert('RGBA');canvas=Image.new('RGBA',(1920,1080),(248,247,241,255))
   if row['model']=='front':
    scale=.995;dest=(450,30)
   else:
    scale=.867;dest=((503 if row['model']=='right' else 809),98)
   im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS);canvas.alpha_composite(im,dest)
   draw=ImageDraw.Draw(canvas);draw.rounded_rectangle((42,30,760,108),18,fill=(235,241,223,255));draw.text((65,42),seg['label'],font=font,fill=(49,65,45,255))
   if seg['name'] in ['07_ankle_pumps','09_heel_march']:
    original=Image.open(lookup[row['model'],row['pose']]).convert('RGBA');detail=original.crop((335,795,690,970)).resize((568,280),Image.Resampling.LANCZOS);draw.rounded_rectangle((42,698,626,994),14,fill=(255,255,255,255),outline=(174,184,161,255),width=2);canvas.alpha_composite(detail,(50,706))
   canvas.convert('RGB').save(path)
  images.append(path);allpaths.append(path)
 assert len(images)==seg['preview_frames'];segments.append((seg,images));print('COMPOSED',seg['name'],len(images),flush=True)
def encode(images,path):
 playlist=path.with_suffix('.ffconcat');lines=['ffconcat version 1.0']
 for p in images:lines.extend(["file '"+p.as_posix()+"'",'option framerate 30','duration 0.033333333333'])
 lines.extend(["file '"+images[-1].as_posix()+"'",'option framerate 30']);playlist.write_text('\n'.join(lines)+'\n')
 cmd=[str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-vf','fps=30','-frames:v',str(len(images)),'-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
 subprocess.run(cmd,check=True);print('VIDEO',path.name,len(images),flush=True)
for seg,images in segments:
 path=V/(seg['name']+'.mp4')
 encode(images,path)
assert len(allpaths)==18000
playlist=V/'segments.ffconcat';playlist.write_text('ffconcat version 1.0\n'+''.join("file '"+(V/(seg['name']+'.mp4')).as_posix()+"'\n" for seg,images in segments));subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-an','-c','copy','-movflags','+faststart',str(V/'secchan_ep01_silent_1080p.mp4')],check=True);print('FULL VIDEO CONCATENATED WITHOUT REENCODING',flush=True)
(V/'video-build.json').write_text(json.dumps(dict(width=1920,height=1080,fps=30,frames=18000,duration=600,audio=False,labels='section names only',foot_inset=['07_ankle_pumps','09_heel_march']),indent=2))
