exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import subprocess,itertools,shutil,html
from scipy.interpolate import CubicSpline
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
idx={r['name']:r for r in read(T/'motions/index.json')};maps=read(Z/'frame-map.json');tracks=read(Z/'tracks.json');V=Z/'video';V.mkdir(exist_ok=True);C=Z/'composed';C.mkdir(exist_ok=True);G=Z/'overlays';G.mkdir(exist_ok=True)
look={};unique={}
for scene in SCENES:
 for p in read(Z/(scene+'-poses.json')):unique[p['name']]=p
for i,p in enumerate(unique.values()):look[p['name']]=Z/'renders'/f'batch_{i//40*40:04d}'/(p['name']+'.png')
lastprint=time.time()
def wait_png(path):
 global lastprint
 started=time.time()
 while not path.exists():
  if time.time()-started>3600:raise RuntimeError('Native render wait timeout '+str(path))
  if time.time()-lastprint>25:print('WAIT NATIVE',path.parent.name,path.name,flush=True);lastprint=time.time()
  time.sleep(.5)
 # A file can exist while Native is still writing it. Verify and retry briefly.
 for attempt in range(10):
  try:
   with Image.open(path) as im:im.load();assert im.size==(2048,2048)
   return
  except Exception:
   if attempt==9:raise
   time.sleep(.5)
def clean(name):
 path=C/(name+'.png')
 if not path.exists():
  wait_png(look[name]);im=composite(Image.open(look[name]),'#F7F3E9');im.save(path,compress_level=2)
 return path
def line(scene,group,arrow=False,depth=False):
 events=[e for e in idx[scene]['events'] if e['group']==group];start=events[0]['local_onset'];period=events[0]['period'];rows=[r for r in tracks[scene] if start*30<=r['frame']<=(start+period)*30];n=next(iter(rows[0]['points']));xy=np.array([r['points'][n] for r in rows]);xy[-1]=xy[0]
 t=np.array([r['frame'] for r in rows],float);smooth=CubicSpline(t,xy,bc_type='periodic')(np.linspace(t[0],t[-1],181));points=[tuple(p) for p in smooth];over=Image.new('RGBA',(2048,2048));d=ImageDraw.Draw(over)
 if depth:
  # One 3/4 arc, not an invented track: actual 2D projection, shaded near/far width.
  pts=smooth[25:160]
  for k in range(len(pts)-1):
   strength=np.sin(np.pi*k/(len(pts)-1));w=round(9+11*strength);a=round(130+110*strength);d.line([tuple(pts[k]),tuple(pts[k+1])],fill=(39,57,60,a),width=w+6)
  for k in range(len(pts)-1):
   strength=np.sin(np.pi*k/(len(pts)-1));w=round(5+9*strength);a=round(160+95*strength);d.line([tuple(pts[k]),tuple(pts[k+1])],fill=(255,255,255,a),width=w)
  j=159
 else:d.line(points,fill=(37,91,104,145),width=7,joint='curve');j=55
 if arrow or depth:
  pt=smooth[j];direction=smooth[j]-smooth[j-4];direction/=np.linalg.norm(direction);normal=np.array([-direction[1],direction[0]]);length=25 if depth else 18;width=15 if depth else 10;tip=pt+direction*length*.55;base=pt-direction*length*.45;tri=[tuple(tip),tuple(base+normal*width),tuple(base-normal*width)];d.polygon(tri,fill=(255,255,255,245) if depth else (37,91,104,215));
  if depth:d.line(tri+[tri[0]],fill=(39,57,60,245),width=4)
 base=f'{scene}-g{group}';suffix='-3d-arrow' if depth else '-integrated' if arrow else '-trajectory';over.save(G/(base+suffix+'.png'))
 coords=' '.join(f'{x:.3f},{y:.3f}' for x,y in smooth);extra=''
 if arrow and not depth:extra='<polygon points="'+ ' '.join(f'{x:.3f},{y:.3f}' for x,y in tri)+'" fill="#255B68" fill-opacity="0.85"/>'
 if not depth:(G/(base+suffix+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048"><polyline points="'+coords+'" fill="none" stroke="#255B68" stroke-opacity="0.57" stroke-width="7" stroke-linejoin="round"/>'+extra+'</svg>\n',encoding='utf-8',newline='\n')
 return over
overlays={}
for scene in SCENES:
 for group in [1,2]:
  overlays[scene,group]=line(scene,group);line(scene,group,arrow=True)
arrow=line('03_shoulders',1,depth=True)
def group_for(scene,f):
 for g in [1,2]:
  es=[e for e in idx[scene]['events'] if e['group']==g];lo=round(es[0]['local_onset']*30);hi=round((es[-1]['local_onset']+es[-1]['period'])*30)
  if lo<=f<hi:return g
 return 0
def encode(imgs,path,size=2048):
 if path.exists():return
 lines=['ffconcat version 1.0']
 for p,g in itertools.groupby(imgs):
  n=sum(1 for _ in g);lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
 lines.extend(["file '"+imgs[-1].as_posix()+"'",'option framerate 30']);pl=path.with_suffix('.ffconcat');pl.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');subprocess.run([str(FF),'-hide_banner','-loglevel','error','-xerror','-y','-safe','0','-f','concat','-i',str(pl),'-frames:v',str(len(imgs)),'-vf','fps=30'+(f',scale={size}:{size}:flags=lanczos' if size!=2048 else ''),'-an','-c:v','h264_qsv','-global_quality','18','-pix_fmt','nv12','-movflags','+faststart',str(path)],check=True)
for scene in SCENES:
 cleanimgs=[];ghostimgs=[];arrowimgs=[];stamp=time.time()
 for f,name in enumerate(maps[scene]):
  cp=clean(name);cleanimgs.append(cp);group=group_for(scene,f);gp=C/(scene+f'-g{group}-'+name+'.png') if group else cp
  if group and not gp.exists():
   im=Image.open(cp).convert('RGBA');im.alpha_composite(overlays[scene,group]);im.convert('RGB').save(gp,compress_level=2)
  ghostimgs.append(gp)
  if scene=='03_shoulders' and group==1:
   ap=C/(scene+'-3d-'+name+'.png')
   if not ap.exists():
    im=Image.open(cp).convert('RGBA');im.alpha_composite(arrow);im.convert('RGB').save(ap,compress_level=2)
   arrowimgs.append(ap)
  if f%300==0:print('COMPOSED',scene,f,len(maps[scene]),flush=True)
 encode(cleanimgs,V/(scene+'-clean-2048.mp4'));encode(ghostimgs,V/(scene+'-ghost-2048.mp4'))
 if arrowimgs:encode(arrowimgs,V/(scene+'-front-arrow-2048.mp4'))
 put(Z/(scene+'-media-index.json'),dict(clean=[str(p) for p in cleanimgs],ghost=[str(p) for p in ghostimgs],arrow=[str(p) for p in arrowimgs]));print('ENCODED ZOOM',scene,time.time()-stamp,flush=True)
print('ZOOM MEDIA COMPLETE',flush=True)
