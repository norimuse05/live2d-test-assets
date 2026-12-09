exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
import subprocess,itertools
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();V=B/'video';V.mkdir(exist_ok=True);C=B/'composed-r2';C.mkdir(exist_ok=True)
while True:
 if (B/'render-index.json').exists():
  lookup=read(B/'render-index.json')
  if lookup and all('renders-r2' in p or 'cycle-probe-r2' in p for p in lookup.values()):break
 time.sleep(.5)
maps=read(B/'frame-map.json');bg=Image.open(REPO/'refs/background/bg-livingroom-v2.1-b.png').convert('RGBA');assert bg.size==(1920,1080)
def compose(name):
 path=C/(name+'.png')
 if not path.exists():
  with Image.open(lookup[name]) as im:
   im.load();assert im.size==(1024,1024);canvas=bg.copy();canvas.alpha_composite(im.convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));canvas.convert('RGB').save(path,compress_level=2)
 return path
def encode(files,path):
 assert not path.exists(),'Preserve old video before retry: '+str(path)
 lines=['ffconcat version 1.0']
 for p,g in itertools.groupby(files):
  n=sum(1 for _ in g);lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
 lines.extend(["file '"+files[-1].as_posix()+"'",'option framerate 30']);playlist=path.with_suffix('.ffconcat');playlist.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');subprocess.run([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-safe','0','-f','concat','-i',str(playlist),'-frames:v',str(len(files)),'-vf','fps=30','-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(path)],check=True)
images={}
for scene,names in maps.items():
 files=[compose(n) for n in names];images[scene]=[str(p) for p in files];encode(files,V/(scene+'.mp4'));print('BREATH SEGMENT ENCODED',scene,len(files),flush=True)
put(B/'composed-frame-map.json',images);source=REPO/'reports/ep01-v3-retiming/stage03-render/segments';plan=read(B/'plan.json');segments=[]
for s in read(T/'motions/index.json'):
 n=s['name'];p=V/(n+'.mp4') if n in maps else source/(n+'.mp4')
 if n not in maps:assert sha(p)==plan['other_segments'][n]['segment_sha256']
 segments.append(dict(scene=n,path=str(p),start_seconds=s['global_start'],seconds=s['duration'],frames=s['preview_frames'],newly_rendered=n in maps))
playlist=V/'full.ffconcat';playlist.write_text('ffconcat version 1.0\n'+''.join("file '"+Path(s['path']).as_posix()+"'\n" for s in segments),encoding='utf-8',newline='\n');full=V/'ep01-v3-2-retimed-1080p.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-safe','0','-f','concat','-i',str(playlist),'-an','-c','copy','-movflags','+faststart',str(full)],check=True);put(B/'segments-used.json',segments)
demo=V/'01_breath-one-cycle-1080p.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-ss','20.7','-i',str(V/'01_breath.mp4'),'-frames:v','240','-an','-c:v','libx264','-preset','veryfast','-threads','4','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(demo)],check=True)
Q=B/'evidence';Q.mkdir(exist_ok=True);selected={621:'01_breath-inhale-start',741:'01_breath-inhale-peak',861:'01_breath-exhale-end'};c=av.open(str(V/'01_breath.mp4'));tiles=[]
for f,frame in enumerate(c.decode(video=0)):
 if f in selected:im=frame.to_image();im.save(Q/(selected[f]+'.png'));tiles.append(im.resize((640,360)))
 if f>=861:break
c.close();sheet=Image.new('RGB',(1920,360));[sheet.paste(im,(i*640,0)) for i,im in enumerate(tiles)];sheet.save(Q/'01_breath-start-peak-end.png');print('FULL BREATH FIX VIDEO READY',flush=True)
