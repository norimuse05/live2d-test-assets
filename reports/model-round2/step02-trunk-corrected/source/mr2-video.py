exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess,shutil,itertools
sys.path.insert(0,str(Path('tmp/video-tools').resolve()))
import av
stage=sys.argv[1];V=O/f'stage{stage}'/'video';V.mkdir(exist_ok=True);C=V/'composed';C.mkdir(exist_ok=True)
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',32)
lookup={(model,p['name']):p['image'] for model in ['front','right','left'] for p in read(O/f'stage{stage}'/f'{model}-unique-poses.json')}
rows=read(E/'audit/all-frame-map.json');index=read(E/'motions/index.json');segments=[]
for seg in index:
 images=[]
 for r in rows:
  if r['segment']!=seg['name'] or r['endpoint']:continue
  path=C/(seg['name']+'_'+r['pose']+'.png')
  if not path.exists():
   im=Image.open(lookup[r['model'],r['pose']]).convert('RGBA');canvas=Image.open(REPO/'reviews/background-v2/bg-livingroom-v2.png').convert('RGBA');d=ImageDraw.Draw(canvas)
   size=1019 if r['model']=='front' else 888;dest=(450,30) if r['model']=='front' else ((503 if r['model']=='right' else 809),98)
   canvas.alpha_composite(im.resize((size,size),Image.Resampling.LANCZOS),dest);d.text((44,34),seg['label'],font=font,fill='#F5EDDC');d.text((44,78),'MODEL ROUND 2 / CHAIR / EP01 REGRESSION',font=font,fill='#D5B17D')
   if seg['name'] in ['07_ankle_pumps','09_heel_march']:
    detail=im.crop((293,696,604,849)).resize((568,280),Image.Resampling.LANCZOS);d.rounded_rectangle((42,698,626,994),14,fill='#503C28',outline='#D5B17D',width=2);canvas.alpha_composite(detail,(50,706))
   canvas.convert('RGB').save(path)
  images.append(path)
 assert len(images)==seg['preview_frames'];segments.append((seg,images));print('COMPOSED',seg['name'],len(images),flush=True)
def encode(images,path):
 if path.exists():return
 playlist=path.with_suffix('.ffconcat');lines=['ffconcat version 1.0']
 runs=[(p,sum(1 for _ in group)) for p,group in itertools.groupby(images)]
 for p,n in runs:lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
 lines.extend(["file '"+images[-1].as_posix()+"'",'option framerate 30']);playlist.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 codec=['-c:v','h264_qsv','-global_quality','18','-look_ahead','0','-pix_fmt','nv12']
 subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-vf','fps=30','-frames:v',str(len(images)),'-an']+codec+['-movflags','+faststart',str(path)],check=True);print('ENCODED',path.name,'input_runs',len(runs),'frames',len(images),flush=True)
for seg,images in segments:encode(images,V/(seg['name']+'.mp4'))
playlist=V/'segments.ffconcat';playlist.write_text('ffconcat version 1.0\n'+''.join("file '"+(V/(seg['name']+'.mp4')).as_posix()+"'\n" for seg,images in segments),encoding='utf-8',newline='\n')
full=V/'ep01-all13-1080p.mp4'
if not full.exists():subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-an','-c','copy','-movflags','+faststart',str(full)],check=True)
montage=[]
for seg,images in segments:
 start=len(images)//2;montage+=images[max(0,start-60):start+60]
encode(montage,V/'chair-all13-short.mp4')
# Decode the actual final stream, not only the PNG inputs. Select regular frames and high-risk knee frames for visible inspection.
selected=set(range(0,18000,150))|set(range(12300,14100,45));frames=[];count=0;quality=[];expectedpaths=[p for seg,images in segments for p in images];container=av.open(str(full));stream=container.streams.video[0]
for frame in container.decode(video=0):
 if count in selected:
  actual=frame.to_image();frames.append((count,actual.resize((384,216))));a=np.array(actual.crop((450,30,1697,1049)),dtype=float);b=np.array(Image.open(expectedpaths[count]).crop((450,30,1697,1049)),dtype=float);mse=float(np.mean((a-b)**2));quality.append(dict(frame=count,psnr_db=float(10*np.log10(255**2/max(mse,1e-12)))))
 count+=1
assert count==18000
for start in range(0,len(frames),30):
 sheet=Image.new('RGB',(384*5,242*6),'#201C18');d=ImageDraw.Draw(sheet)
 for j,(n,im) in enumerate(frames[start:start+30]):x=j%5*384;y=j//5*242;sheet.paste(im,(x,y));d.text((x+4,y+216),f'frame {n} / {n/30:.2f}s',fill='white')
 sheet.save(V/f'decoded-contact-{start//30:02d}.jpg',quality=92)
put(V/'verification.json',dict(width=stream.width,height=stream.height,fps=str(stream.average_rate),frames_decoded=count,duration_seconds=600,audio_streams=len(container.streams.audio),selected_frames=len(frames),sha256=sha(full),source_unique_poses=2160,all_timeline_samples=18013,background='reviews/background-v2/bg-livingroom-v2.png',background_sha256=sha(REPO/'reviews/background-v2/bg-livingroom-v2.png')))
put(V/'encoded-source-comparison.json',dict(method='Decoded MP4 frames compared to their exact expected composed PNG at the same timeline frame; crop [450,30,1697,1049]. Repeated identical source runs have exact rational 30fps durations.',encoder='Intel QSV, ICQ18, tested locally',minimum_psnr_db=min(r['psnr_db'] for r in quality),samples=quality))
print('VIDEO VERIFIED',count,'frames',full.stat().st_size,flush=True)
