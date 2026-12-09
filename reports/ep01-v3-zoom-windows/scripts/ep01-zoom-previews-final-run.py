exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import subprocess
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();P=Z/'previews-r2';P.mkdir(exist_ok=True);crops=read(OUT/'stage02-audit/recommended-crops.json');idx={r['name']:r for r in read(T/'motions/index.json')};maps=read(Z/'frame-map.json')
font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',24);allframes=[];mainframes=[];previewindex=[]
def encodepipe(images,path,size):
 if path.exists():return
 proc=subprocess.Popen([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
 for im in images:proc.stdin.write(im.tobytes())
 proc.stdin.close();code=proc.wait();assert code==0,(path,code)
for scene in SCENES:
 while not (Z/(scene+'-media-index.json')).exists():time.sleep(1)
 paths=read(Z/(scene+'-media-index.json'));groups=[]
 for group in [1,2]:
  es=[e for e in idx[scene]['events'] if e['group']==group];start=round(es[0]['local_onset']*30);period=round(es[0]['period']*30);groups.append((group,start,period))
 needed={f for group,start,period in groups for f in range(start,start+period)};main={};movie=REPO/'reports/ep01-v3-retiming/stage03-render/segments'/(scene+'.mp4');con=av.open(str(movie))
 for f,fr in enumerate(con.decode(video=0)):
  if f in needed:main[f]=fr.to_image()
  if f>max(needed):break
 con.close();c=crops[scene];box=(c['x'],c['y'],c['x']+c['width'],c['y']+c['height']);demo=[];within=[]
 for group,start,period in groups:
  overlay=Image.open(Z/'overlays'/(scene+f'-g{group}-integrated.png')).convert('RGBA')
  if scene=='02_neck':overlay=Image.open(Z/'overlays'/(scene+f'-g{group}-short-arc.png')).convert('RGBA')
  for f in range(start,start+period):
   clean=Image.open(paths['clean'][f]).convert('RGBA');ghost=Image.open(paths['ghost'][f]).convert('RGB');integrated=clean.copy();integrated.alpha_composite(overlay);tiles=[clean,ghost,integrated];board=Image.new('RGB',(1380,460),'#F7F3E9')
   for j,im in enumerate(tiles):board.paste(im.crop(box).resize((460,460),Image.Resampling.LANCZOS).convert('RGB'),(j*460,0))
   # Small QA-only labels; primary delivered videos have no labels.
   d=ImageDraw.Draw(board)
   for j,txt in enumerate(['clean','ghost','integrated']):d.rectangle((j*460,432,j*460+150,459),fill='#F7F3E9');d.text((j*460+8,432),txt,font=font,fill='#2F4230')
   fp=P/f'{scene}_{f:04d}_compare.png';board.save(fp,compress_level=1);demo.append(fp)
   body=main[f].copy();window=integrated.crop(box).resize((460,460),Image.Resampling.LANCZOS).convert('RGB');body.paste(window,(1420,90));bd=ImageDraw.Draw(body);bd.rectangle((1420,40,1879,89),fill='#2F4230');bd.text((1452,48),'動かし方の見本',font=font,fill='white');bd.rectangle((1418,88,1881,551),outline='#2F4230',width=3);fp=P/f'{scene}_{f:04d}_main.png';body.save(fp,compress_level=1);within.append(fp)
  previewindex.append(dict(scene=scene,group=group,preview_start_seconds=len(allframes)/30+len(demo)/30-period/30,source_local_start_seconds=start/30,source_main_start_seconds=idx[scene]['global_start']+start/30,seconds=period/30))
 encodepipe((Image.open(p).convert('RGB') for p in demo),P/(scene+'-460-comparison.mp4'),(1380,460));encodepipe((Image.open(p).convert('RGB') for p in within),P/(scene+'-window-in-main-1080p.mp4'),(1920,1080));allframes.extend(demo);mainframes.extend(within)
 contact=Image.new('RGB',(460*4,460*2),'#F7F3E9')
 for j,(group,start,period) in enumerate(groups):
  for q in range(4):
   f=start+round(q*period/4);im=Image.open(P/f'{scene}_{f:04d}_compare.png');contact.paste(im.crop((920,0,1380,460)),(q*460,j*460))
 contact.save(P/(scene+'-direction-contact.png'));print('PREVIEW',scene,flush=True)
encodepipe((Image.open(p).convert('RGB') for p in allframes),P/'460-window-comparison.mp4',(1380,460));encodepipe((Image.open(p).convert('RGB') for p in mainframes),P/'window-in-main-1080p.mp4',(1920,1080));put(P/'preview-index.json',previewindex);print('ALL PREVIEWS COMPLETE',flush=True)
