exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
import subprocess
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();ix=read(B/'render-index.json');fm=read(B/'frame-map.json')['stretch'];oldix=read(FIRST/'render-index.json');oldfm=read(FIRST/'frame-map.json')['stretch'];ev=B/'evidence';ev.mkdir(exist_ok=True);vd=B/'video';vd.mkdir(exist_ok=True)
def rawframe(f,old=False):return Image.open((oldix[oldfm[f]] if old else ix[fm[f]])).convert('RGBA')
def frame(f,old=False):return full(rawframe(f,old))
media=[]
for kind,w,h in [('1080p',1920,1080),('shorts',1080,1920)]:
 path=vd/f'stretch-retrial-9s-{kind}.mp4';assert not path.exists();args=[str(FF),'-hide_banner','-loglevel','error','-xerror','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(path)];proc=subprocess.Popen(args,stdin=subprocess.PIPE)
 for f in range(270):
  im=frame(f)
  if kind=='shorts':im=im.crop((656,0,1264,1080)).resize((1080,1920),Image.Resampling.LANCZOS)
  proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0;count=0;c=av.open(str(path))
 for decoded in c.decode(video=0):
  assert (decoded.width,decoded.height)==(w,h)
  if count in [0,90,105,120,150,165,180,269]:decoded.to_image().save(ev/f'{kind}-video-f{count:04d}.png')
  count+=1
 c.close();assert count==270;media.append(dict(path=str(path),sha256=sha(path),frames=count,width=w,height=h,seconds=9,all_frames_decoded=True))
 print('VIDEO',kind,count,flush=True)
font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',17)
fs=[0,45,90,105,120,150,165,180,225,270]
for f in fs:
 frame(f).save(ev/f'full-f{f:04d}.png')
 out=Image.new('RGB',(1440,667),'#F7F3E9');d=ImageDraw.Draw(out)
 for j,old in enumerate([True,False]):out.paste(frame(f,old).crop((700,40,1220,500)).resize((720,637)),(j*720,30));d.text((j*720+5,5),('修正前' if old else '再試用（最終候補）')+f' f{f:04d} / {f/30:.3f}s',font=font,fill='#203020')
 out.save(ev/f'compare-f{f:04d}.png')
ids=list(range(0,271,10));cw,ch=640,330;out=Image.new('RGB',(4*cw,((len(ids)+3)//4)*ch),'#F7F3E9');d=ImageDraw.Draw(out)
for i,f in enumerate(ids):
 for j,old in enumerate([True,False]):out.paste(frame(f,old).crop((770,260,1150,470)).resize((320,282)),(i%4*cw+j*320,i//4*ch))
 d.text((i%4*cw+4,i//4*ch+284),f'f{f:04d} 前 | 後   R/L={read(B/"poses.json")[f]["parameters"]["ExArmRaiseR"]}',font=font,fill='#203020')
out.save(ev/'every10frames-shoulder-before-after.jpg',quality=95)
pix=[];deltas=[]
for f in range(271):
 a=np.array(rawframe(f,True));b=np.array(rawframe(f));diff=np.max(abs(a.astype(int)-b.astype(int)),axis=2);mask=diff>2;ys,xs=np.nonzero(mask);roi=diff[255:345,380:650];deltas.append((int((roi>2).sum()),f));pix.append(dict(frame=f,changed_pixels_over2=int(mask.sum()),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if mask.any() else None,face_glasses_roi_changed_pixels=int((diff[110:260,430:590]>2).sum())))
put(B/'pixel-audit.json',pix);put(B/'media-verification.json',media);put(B/'sampling.json',dict(endpoint_samples=271,dense_sample_step=10,dense_sample_frames=ids,largest_changed_shoulder_frame=max(deltas)[1],largest_changed_shoulder_pixels=max(deltas)[0],note='Largest pixel change is not an automatic visual defect score.'))
print('MEDIA COMPLETE',media,flush=True)
