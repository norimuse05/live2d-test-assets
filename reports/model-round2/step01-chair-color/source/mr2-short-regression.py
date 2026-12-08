exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
stage=sys.argv[1];V=O/f'stage{stage}'/'video';V.mkdir(exist_ok=True);C=V/'composed';C.mkdir(exist_ok=True);font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',32)
lookup={(model,p['name']):p['image'] for model in ['front','right','left'] for p in read(O/f'stage{stage}'/f'{model}-unique-poses.json')};mapping=read(E/'audit/all-frame-map.json');images=[]
for seg in read(E/'motions/index.json'):
 rows=[r for r in mapping if r['segment']==seg['name'] and not r['endpoint']];mid=len(rows)//2
 for r in rows[mid-60:mid+60]:
  path=C/(seg['name']+'_'+r['pose']+'.png')
  if not path.exists():
   im=Image.open(lookup[r['model'],r['pose']]).convert('RGBA');canvas=Image.open(REPO/'reviews/background-v2/bg-livingroom-v2.png').convert('RGBA');d=ImageDraw.Draw(canvas);size=1019 if r['model']=='front' else 888;dest=(450,30) if r['model']=='front' else ((503 if r['model']=='right' else 809),98);canvas.alpha_composite(im.resize((size,size),Image.Resampling.LANCZOS),dest);d.text((44,34),seg['label'],font=font,fill='#F5EDDC');d.text((44,78),'MODEL ROUND 2 / CHAIR / EP01 REGRESSION',font=font,fill='#D5B17D')
   if seg['name'] in ['07_ankle_pumps','09_heel_march']:
    detail=im.crop((293,696,604,849)).resize((568,280),Image.Resampling.LANCZOS);d.rounded_rectangle((42,698,626,994),14,fill='#503C28',outline='#D5B17D',width=2);canvas.alpha_composite(detail,(50,706))
   canvas.convert('RGB').save(path)
  images.append(path)
 print('SHORT COMPOSED',seg['name'],flush=True)
lines=['ffconcat version 1.0']
for p in images:lines.extend(["file '"+p.as_posix()+"'",'option framerate 30','duration 0.033333333333'])
lines.extend(["file '"+images[-1].as_posix()+"'",'option framerate 30']);pl=V/'short.ffconcat';pl.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();path=V/'chair-all13-short.mp4'
subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(pl),'-frames:v',str(len(images)),'-an','-c:v','libx264','-preset','veryfast','-crf','20','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],check=True)
c=av.open(str(path));st=c.streams.video[0];count=0;sheet=Image.new('RGB',(480*4,295*7),'#201C18');d=ImageDraw.Draw(sheet)
for fr in c.decode(video=0):
 if count%60==0:
  i=count//60;x=i%4*480;y=i//4*295;sheet.paste(fr.to_image().resize((480,270)),(x,y));d.text((x+4,y+272),f'F{count} / {count/30:g}s',fill='white')
 count+=1
assert count==1560;sheet.save(V/'short-decoded-contact.jpg',quality=94);put(V/'short-verification.json',dict(frames=count,duration=52,fps=str(st.average_rate),width=st.width,height=st.height,audio_streams=len(c.streams.audio),sha256=sha(path),source='13 segments, four seconds from the middle of each; not the complete 600-second playback'))
print('SHORT VIDEO VERIFIED',count,flush=True)
