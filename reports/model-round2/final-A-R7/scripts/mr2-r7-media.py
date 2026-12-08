exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=O/'final-instructions/R7-work';V=T/'evidence';V.mkdir(exist_ok=True);root=Path(read(T/'demo-render.json')['directory']);ps=read(T/'demo-poses.json');lookup={p['name']:next(root.glob('batch_*/'+p['name']+'.png')) for p in ps};BG=REPO/'refs/background/bg-livingroom-v2.1-b.png';bg=Image.open(BG).convert('RGBA');images={};font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',22)
for p in ps:
 im=bg.copy();im.alpha_composite(Image.open(lookup[p['name']]).convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));out=V/(p['name']+'.png');im.convert('RGB').save(out);images[p['name']]=out
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();verification=[]
for kind in ['body','face']:
 rows=read(T/(kind+'-timeline.json'));lines=['ffconcat version 1.0']
 for r in rows[:-1]:lines.extend(["file '"+images[r['pose']].as_posix()+"'",'option framerate 30','duration 0.033333333333'])
 lines.extend(["file '"+images[rows[-2]['pose']].as_posix()+"'",'option framerate 30']);pl=T/(kind+'.ffconcat');pl.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');video=V/f'R7-twist-{kind}-12sec-1080p.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(pl),'-frames:v','360','-vf','fps=30','-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(video)],check=True);c=av.open(str(video));frames=[];count=0
 for fr in c.decode(video=0):
  if count%10==0:frames.append((count,fr.to_image().crop((670,100,1280,790)).resize((265,300))))
  count+=1
 assert count==360;sheet=Image.new('RGB',(265*6,327*6),'#201C18');draw=ImageDraw.Draw(sheet)
 for i,(num,im) in enumerate(frames):x=i%6*265;y=i//6*327;sheet.paste(im,(x,y));draw.text((x+3,y+300),f'F{num} / {num/30:.3f}s',font=font,fill='white')
 sheet.save(V/f'R7-{kind}-every10frames.png');verification.append(dict(kind=kind,width=c.streams.video[0].width,height=c.streams.video[0].height,decoded_frames=count,fps=str(c.streams.video[0].average_rate),duration_seconds=12,audio_streams=len(c.streams.audio),sha256=sha(video),background_sha256=sha(BG),labels_in_video=False));print('R7 VIDEO VERIFIED',kind,count,flush=True)
keys=read(T/'key-poses.json');sheets={};widthrows=[];neutral=next(p for p in keys if p['name']=='key_0_0');neutralactor=np.array(Image.open(lookup[neutral['name']]).convert('RGBA'));ys=np.arange(300,441)
def shirt_width(a):r,g,b=[a[:,:,c].astype(float) for c in range(3)];mask=(a[:,:,3]>200)&(g>110)&(b-g>10)&(b-r>20);result=[]
# Row envelopes are measured in the chest/abdomen band; wristbands lie outside it.
def widths(a):
 r,g,b=[a[:,:,c].astype(float) for c in range(3)];mask=(a[:,:,3]>200)&(g>110)&(b-g>10)&(b-r>20);out=[]
 for y in ys:
  xs=np.flatnonzero(mask[y,300:620])+300;out.append(float(xs.max()-xs.min()+1) if len(xs) else 0)
 return np.array(out)
nw=widths(neutralactor);valid=nw>=15
for face in [0,1]:
 chosen=[p for p in keys if p['name'].startswith('key_') and p['name'].endswith('_'+str(face))];sheet=Image.new('RGB',(480*5,570),'#201C18');draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(chosen):im=Image.open(images[p['name']]);sheet.paste(im.crop((670,100,1280,790)).resize((480,543)),(i*480,0));draw.text((i*480+5,546),p['name'],fill='white');q=p['parameters']['ExTorsoTwist'];w=widths(np.array(Image.open(lookup[p['name']]).convert('RGBA')));rat=w[valid]/nw[valid];widthrows.append(dict(q=q,face=face,minimum_visible_width_ratio=float(rat.min()),worst_native_row=int(ys[valid][np.argmin(rat)]*2),neutral_width_native=float(nw[valid][np.argmin(rat)]*2),current_width_native=float(w[valid][np.argmin(rat)]*2)))
  # R6 and R5 have identical twist-only geometry at Shrug=0 (B scope guard).
  # Compare the cached R5 source for the exact same baseline arm posture.
 sheet.save(V/f'R7-five-keys-face{face}.png')
 for q in [-1,1]:
  p=next(p for p in chosen if p['parameters']['ExTorsoTwist']==q);oldfile=O/'renders/stage2v-demo'/('key_'+str(q).replace('-','m')+'_'+str(face)+'.png');
  if oldfile.exists():old=bg.copy();old.alpha_composite(Image.open(oldfile).convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));pair=Image.new('RGB',(1220,690));pair.paste(old.crop((650,90,1260,780)),(0,0));pair.paste(Image.open(images[p['name']]).crop((650,90,1260,780)),(610,0));ImageDraw.Draw(pair).text((8,8),'R6 (R5 twist, Shrug=0) / R7',font=font,fill='white');pair.save(V/f'R6-R7-q{q}-face{face}.png')
extra=[p for p in keys if p['name'].startswith('compound')];sheet=Image.new('RGB',(480*4,570*2),'#201C18');draw=ImageDraw.Draw(sheet)
for i,p in enumerate(extra):x=i%4*480;y=i//4*570;sheet.paste(Image.open(images[p['name']]).crop((670,100,1280,790)).resize((480,543)),(x,y));draw.text((x+3,y+546),p['name'],fill='white')
sheet.save(V/'R7-compound-poses.png');put(T/'visible-shirt-width.json',dict(method='Blue-shirt pixel row envelope in the original 896px Native render, y=300..440 (Native canvas y=600..880), x=300..619; neutral rows >=15px; all rows retained, no best-row selection; ratios unchanged by final placement.',rows=widthrows));put(T/'video-verification.json',verification);print('R7 MEDIA COMPLETE, shirt widths',widthrows,flush=True)
