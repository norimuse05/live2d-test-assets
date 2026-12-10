exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import subprocess,shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
index=read(B/'render-index.json');maps=read(B/'frame-map.json');v=B/'video';v.mkdir(exist_ok=True);ev=B/'evidence';ev.mkdir(exist_ok=True)
def frame(n):return full(Image.open(index[n]))
def clip(scene):
 path=v/(scene+'-one-cycle-1080p.mp4');assert not path.exists()
 args=[str(FF),'-hide_banner','-loglevel','error','-xerror','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
 proc=subprocess.Popen(args,stdin=subprocess.PIPE)
 for n in maps[scene][:-1]:proc.stdin.write(frame(n).tobytes())
 proc.stdin.close();assert proc.wait()==0
 c=av.open(str(path));count=0;selected={0,30,60,90,120,150,180,210,240,269} if scene=='stretch' else {0,15,30,45,60,75,90,105,119}
 for f in c.decode(video=0):
  assert (f.width,f.height)==(1920,1080)
  if count in selected:f.to_image().save(ev/f'{scene}-video-f{count:04d}.png')
  count+=1
 c.close();assert count==len(maps[scene])-1
 return dict(path=str(path),frames=count,seconds=count/30,width=1920,height=1080,sha256=sha(path),all_frames_decoded=True)
media={scene:clip(scene) for scene in maps};put(B/'media-verification.json',media)
for scene,fs in [('stretch',[0,45,90,120,150,180,225,270]),('ankle',[0,15,30,45,60,75,90,105,120])]:
 for f in fs:frame(maps[scene][f]).save(ev/f'{scene}-f{f:04d}.png')
 # Dense montage uses real 1080p composition sampled every ten frames, endpoint included.
 ids=sorted(set(range(0,len(maps[scene]),10))|{len(maps[scene])-1});cw,ch=480,300;sheet=Image.new('RGB',(1920,((len(ids)+3)//4)*ch),'#F7F3E9');d=ImageDraw.Draw(sheet);font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',15)
 for i,f in enumerate(ids):sheet.paste(frame(maps[scene][f]).resize((480,270)),(i%4*cw,i//4*ch));d.text((i%4*cw+5,i//4*ch+273),f'{scene} f{f:04d} / {f/30:.3f}s',font=font,fill='#203020')
 sheet.save(ev/(scene+'-every10frames.jpg'),quality=94)
# Shoulder/axilla detail at high-angle approach, peak, and return; all images are actual renders.
fs=[90,105,120,150,165,180];sheet=Image.new('RGB',(720*3,640*2),'#F7F3E9');d=ImageDraw.Draw(sheet)
for i,f in enumerate(fs):
 im=frame(maps['stretch'][f]);crop=im.crop((700,40,1220,500));crop=crop.resize((720,637));sheet.paste(crop,(i%3*720,i//3*640));d.text((i%3*720+6,i//3*640+5),f'f{f:04d}',fill='#C02020')
sheet.save(ev/'stretch-high-angle-details.png')
fs=[0,15,30,45,60,75,90,105,120];sheet=Image.new('RGB',(600*3,410*3),'#F7F3E9');d=ImageDraw.Draw(sheet)
for i,f in enumerate(fs):
 im=frame(maps['ankle'][f]);crop=im.crop((790,755,1080,1030)).resize((420,398));sheet.paste(crop,(i%3*600,i//3*410));d.text((i%3*600+425,i//3*410+10),f'f{f:04d}',fill='#203020')
sheet.save(ev/'ankle-quarter-cycle-details.png')
print('EP04 MEDIA',json.dumps(media),flush=True)
