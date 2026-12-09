exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess,itertools,shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=Path(r'C:\live2d-test\ep01-v3-retiming');C=T/'composed';BG=Image.open(REPO/'refs/background/bg-livingroom-v2.1-b.png').convert('RGBA');lookup=read(T/'render-index.json');rows=[r for r in read(T/'all-frame-map.json') if r['segment']=='01_breath' and not r['endpoint']];imgs=[]
for r in rows:
 p=C/(r['model']+'_'+r['pose']+'.png')
 if not p.exists():
  a=BG.copy();a.alpha_composite(Image.open(lookup[r['model']+'/'+r['pose']]).convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));a.convert('RGB').save(p)
 imgs.append(p)
lines=['ffconcat version 1.0']
for p,g in itertools.groupby(imgs):n=sum(1 for _ in g);lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
lines.extend(["file '"+imgs[-1].as_posix()+"'",'option framerate 30']);pl=T/'video/01_breath-final.ffconcat';pl.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();out=T/'video/01_breath-final.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-safe','0','-f','concat','-i',str(pl),'-frames:v','1530','-vf','fps=30','-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(out)],check=True);c=av.open(str(out));assert c.streams.video[0].frames==1530;c.close();old=T/'video/01_breath.mp4';dest=T/'archive/breath-r2/01_breath.mp4';assert not dest.exists();shutil.move(str(old),str(dest));out.replace(old);put(T/'breathing-finalization.json',dict(video_sha256=sha(old),idle_breathing='normal 4sec loop, first1sec blended with preceding segment; C1 joins to8sec exercise at20.7s and back to4sec at44.7s',exercise_inhale_global=[105.7,113.7,121.7],exercise_exhale_global=[109.7,117.7,125.7],duration_seconds=51));print('FINAL BREATH VIDEO READY',flush=True)
