exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import shutil,subprocess,itertools
T=Path(r'C:\live2d-test\ep01-v3-retiming');C=T/'composed';BG=Image.open(REPO/'refs/background/bg-livingroom-v2.1-b.png').convert('RGBA');lookup=read(T/'render-index.json');bad=[];count=0
for p in C.glob('*.png'):
 if time.time()-p.stat().st_mtime<2:continue
 count+=1
 try:
  with Image.open(p) as im:im.verify()
  with Image.open(p) as im:im.load();assert im.size==(1920,1080)
 except Exception as exc:
  kind,name=p.stem.split('_',1);src=Path(lookup[kind+'/'+name]);arc=T/'archive/invalid-composed';arc.mkdir(parents=True,exist_ok=True);shutil.copy2(p,arc/p.name);a=BG.copy();size=1019 if kind=='front' else 888;dest=(450,30) if kind=='front' else ((503 if kind=='right' else 809),98);a.alpha_composite(Image.open(src).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS),dest);temp=p.with_suffix('.repair.png');a.convert('RGB').save(temp);temp.replace(p);bad.append(dict(path=str(p),error=str(exc)));print('REPAIRED INTERRUPTED PNG',p.name,flush=True)
affected=[];mapping=read(T/'all-frame-map.json');badnames={Path(r['path']).name for r in bad};FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
for seg in read(T/'motions/index.json'):
 rows=[r for r in mapping if r['segment']==seg['name'] and not r['endpoint']];imgs=[C/(r['model']+'_'+r['pose']+'.png') for r in rows]
 if not any(p.name in badnames for p in imgs):continue
 affected.append(seg['name']);lines=['ffconcat version 1.0']
 for p,g in itertools.groupby(imgs):n=sum(1 for _ in g);lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
 lines.extend(["file '"+imgs[-1].as_posix()+"'",'option framerate 30']);pl=T/'video'/(seg['name']+'-repaired.ffconcat');pl.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');out=T/'video'/(seg['name']+'-repaired.mp4');subprocess.run([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-safe','0','-f','concat','-i',str(pl),'-frames:v',str(len(imgs)),'-vf','fps=30','-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(out)],check=True);old=T/'video'/(seg['name']+'.mp4');arc=T/'archive/invalid-video';arc.mkdir(exist_ok=True)
 if old.exists():shutil.move(str(old),str(arc/old.name))
 out.replace(old);print('REENCODED REPAIRED SEGMENT',seg['name'],flush=True)
put(T/'interrupted-cache-repair.json',dict(files_checked=count,repaired=bad,reencoded_segments=affected))
