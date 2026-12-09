exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess,itertools,shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=Path(r'C:\live2d-test\ep01-v3-retiming');V=T/'video';V.mkdir(exist_ok=True);C=T/'composed';C.mkdir(exist_ok=True);R=T/'representatives';R.mkdir(exist_ok=True);index=read(T/'motions/index.json');mapping=read(T/'all-frame-map.json');BG=REPO/'refs/background/bg-livingroom-v2.1-b.png';bg=Image.open(BG).convert('RGBA');assert bg.size==(1920,1080);FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();look={};expected=[];representatives=[];source_hashes={};lastprint=time.time()
while not (T/'render-index.json').exists():
 if time.time()-lastprint>30:print('WAITING FINAL RENDER INDEX',flush=True);lastprint=time.time()
 time.sleep(1)
mapping=read(T/'all-frame-map.json');look={tuple(k.split('/',1)):Path(v) for k,v in read(T/'render-index.json').items()}
def compose(kind,name):
 global lastprint
 source=look[kind,name];started=time.time()
 while not source.exists():
  if time.time()-started>900:raise RuntimeError('Native render not available: '+str(source))
  if time.time()-lastprint>25:print('WAITING NATIVE',kind,name,flush=True);lastprint=time.time()
  time.sleep(1)
 path=C/(kind+'_'+name+'.png')
 if not path.exists():
  canvas=bg.copy();size=1019 if kind=='front' else 888;dest=(450,30) if kind=='front' else ((503 if kind=='right' else 809),98);canvas.alpha_composite(Image.open(source).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS),dest);canvas.convert('RGB').save(path)
 source_hashes[kind+'/'+name]=sha(source);return path
def encode(imgs,path):
 if path.exists():
  try:
   con=av.open(str(path));valid=con.streams.video[0].frames==len(imgs);con.close()
  except Exception:valid=False
  if valid:return
  backup=path.with_suffix('.interrupted-r1.mp4');assert not backup.exists();path.rename(backup)
 lines=['ffconcat version 1.0']
 for p,g in itertools.groupby(imgs):n=sum(1 for _ in g);lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
 lines.extend(["file '"+imgs[-1].as_posix()+"'",'option framerate 30']);pl=path.with_suffix('.ffconcat');pl.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(pl),'-frames:v',str(len(imgs)),'-vf','fps=30','-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(path)],check=True)
for s in index:
 rows=[r for r in mapping if r['segment']==s['name'] and not r['endpoint']];imgs=[compose(r['model'],r['pose']) for r in rows];assert len(imgs)==s['preview_frames'];encode(imgs,V/(s['name']+'.mp4'));expected.extend(imgs);f=int(s['events'][0]['local_onset']*30) if s['events'] else len(imgs)//2
 if s['events']:f+=round(s['events'][0]['period']*30/2)
 representatives.append(dict(segment=s['name'],local_frame=f,global_frame=s['global_start']*30+f));print('ENCODED V3 SEGMENT',s['name'],s['duration'],flush=True)
pl=V/'segments.ffconcat';pl.write_text('ffconcat version 1.0\n'+''.join("file '"+(V/(s['name']+'.mp4')).as_posix()+"'\n" for s in index),encoding='utf-8',newline='\n');full=V/'ep01-v3-retimed-1080p-bg-v2.1-b.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(pl),'-an','-c','copy','-movflags','+faststart',str(full)],check=True)
rep={r['global_frame']:r for r in representatives};samples=set(range(0,len(expected),150))|set(rep);quality=[];n=0;c=av.open(str(full));st=c.streams.video[0];contact=Image.new('RGB',(384*4,216*4),'#503C28')
for fr in c.decode(video=0):
 if n in samples:
  actual=fr.to_image();a=np.array(actual,dtype=float);b=np.array(Image.open(expected[n]),dtype=float);mse=float(np.mean((a-b)**2));quality.append(dict(frame=n,psnr_db=float(10*np.log10(255**2/max(mse,1e-12)))))
  if n in rep:
   name=rep[n]['segment'];actual.save(R/(name+'.png'));j=[r['segment'] for r in representatives].index(name);contact.paste(actual.resize((384,216)),(j%4*384,j//4*216))
 n+=1
assert n==18120 and st.width==1920 and st.height==1080 and str(st.average_rate) in ('30','30/1') and len(c.streams.audio)==0
contact.save(T/'representative-contact.png');put(T/'representative-index.json',representatives);put(T/'native-frame-hashes.json',source_hashes);put(T/'video-verification.json',dict(decoded_frames=n,duration_seconds=n/30,width=st.width,height=st.height,fps=str(st.average_rate),audio_streams=0,sha256=sha(full),bytes=full.stat().st_size,background_sha256=sha(BG),labels_in_video=False,composition_layers=['v2.1-b background','Native model RGBA with chair'],minimum_psnr_db=min(r['psnr_db'] for r in quality),decoded_source_comparisons=quality));print('V3 FULL VERIFIED',n,n/30,full.stat().st_size,flush=True)
