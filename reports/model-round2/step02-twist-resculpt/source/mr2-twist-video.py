exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=O/'stage2v';V=T/'evidence';V.mkdir(exist_ok=True);root=O/'renders/stage2v-demo';poses=read(T/'demo-poses.json');font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',27);small=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',20)
bg=Image.open(REPO/'reviews/background-v2/bg-livingroom-v2.png').convert('RGBA');imgs={}
for p in poses:
 im=bg.copy();im.alpha_composite(Image.open(root/(p['name']+'.png')).convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));d=ImageDraw.Draw(im);d.text((40,32),'TORSO TWIST / RESCULPT',font=font,fill='white');d.text((40,82),f"Body {p['parameters']['ExTorsoTwist']:+.3f} / Head {p['parameters']['ParamAngleX']:+.1f}",font=font,fill='#D5B17D');f=V/(p['name']+'.png');im.convert('RGB').save(f);imgs[p['name']]=f
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();ver={}
for kind,timelinefile in [('body','demo-timeline.json'),('face','face-timeline.json')]:
 rows=read(T/timelinefile);lines=['ffconcat version 1.0']
 for r in rows[:-1]:lines.extend(["file '"+imgs[r['pose']].as_posix()+"'",'option framerate 30','duration 0.033333333333'])
 lines.extend(["file '"+imgs[rows[-2]['pose']].as_posix()+"'",'option framerate 30']);playlist=T/(kind+'.ffconcat');playlist.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');out=V/f'twist-{kind}-12sec-1080p.mp4'
 subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-vf','fps=30','-frames:v','360','-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(out)],check=True)
 c=av.open(str(out));samples=[];n=0
 for fr in c.decode(video=0):
  if n%10==0:samples.append((n,fr.to_image().crop((680,60,1240,700)).resize((280,320))))
  n+=1
 assert n==360
 sh=Image.new('RGB',(280*6,345*6),'#503C28');d=ImageDraw.Draw(sh)
 for j,(f,im) in enumerate(samples):x=j%6*280;y=j//6*345;sh.paste(im,(x,y));d.text((x+4,y+320),f'{kind} F{f}',fill='white')
 sh.save(V/f'{kind}-decoded-every10frames.png');ver[kind]=dict(decoded_frames=n,width=c.streams.video[0].width,height=c.streams.video[0].height,fps=str(c.streams.video[0].average_rate),sha256=sha(out))
put(T/'demo-video-verification.json',ver)
# Same coordinate crop for old/new; target normalized independently by seated figure scale.
target=Image.open(REPO/'refs/twist-target/secchan-twist-target-v1.webp').convert('RGB').crop((160,0,1150,1100));target.thumbnail((460,530),Image.Resampling.LANCZOS)
sh=Image.new('RGB',(460*4,580),'#503C28');d=ImageDraw.Draw(sh);sh.paste(target,((460-target.width)//2,35));d.text((8,8),'TARGET v1 (shape reference)',font=small,fill='white')
for i,(f,label) in enumerate([(O/'renders/twist-resculpt-baseline/art0_tw1_head30.png','BEFORE +1 / Head +30'),(root/'key_0_5_1.png','AFTER +0.5 / Head +15'),(root/'key_1_1.png','AFTER +1 / Head +30')],1):
 im=composite(Image.open(f)).crop((260,50,640,470));im.thumbnail((460,530),Image.Resampling.LANCZOS);im=im.resize((460,int(460*im.height/im.width)),Image.Resampling.LANCZOS);sh.paste(im,(460*i,35));d.text((460*i+8,8),label,font=small,fill='white')
sh.save(V/'target-before-after.png')
for face in [0,1]:
 sh=Image.new('RGB',(380*5,455),'#503C28');d=ImageDraw.Draw(sh)
 for j,q in enumerate([-1,-.5,0,.5,1]):
  name=f'key_{q}_{face}'.replace('-','m').replace('.','_');im=composite(Image.open(root/(name+'.png'))).crop((260,50,640,470));sh.paste(im,(380*j,30));d.text((380*j+8,6),f'TWIST {q:+} / HEAD {30*q if face else 0:+}',fill='white')
 sh.save(V/f'five-keys-face-{face}.png')
print('TWO VIDEOS VERIFIED',ver,flush=True)
