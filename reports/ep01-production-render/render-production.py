import sys,json,asyncio,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image
O=Path(r'C:\live2d-test\model-round2');E=Path(r'C:\live2d-test\ep01-results');REPO=Path(r'C:\live2d-test\assets')
def read(p):
 try:return json.loads(Path(p).read_text(encoding='utf-8-sig'))
 except UnicodeDecodeError:return json.loads(Path(p).read_text(encoding='cp932'))
def put(p,d):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
import subprocess,itertools,shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=Path(r'C:\live2d-test\ep01-production');T.mkdir(exist_ok=True);C=T/'composed';C.mkdir(exist_ok=True);V=T/'video';V.mkdir(exist_ok=True);BG=REPO/'refs/background/bg-livingroom-v2.1-b.png';bg=Image.open(BG).convert('RGBA');assert bg.size==(1920,1080);index=read(E/'motions/index.json');mapping=read(E/'audit/all-frame-map.json');new_controls=['ExTorsoTwist','ExTorsoSideBend','ExShoulderShrug'];lookup={};source_records=[]
for model in ['front','right','left']:
 for r in read(O/'stage2v'/f'{model}-unique-poses.json'):
  assert sha(r['image'])==r['sha256'],r['image'];assert all(abs(r['parameters'].get(k,0))<1e-8 for k in new_controls);lookup[model,r['name']]=r;source_records.append(dict(model=model,name=r['name'],image_sha256=r['sha256'],parameters_sha256=digest(r['parameters'])))
motion_hashes={s['name']:dict(can3=sha(E/'motions'/(s['name']+'.can3')),motion3=sha(E/'motions'/(s['name']+'.motion3.json'))) for s in index};put(T/'source-proof.json',dict(model=read(O/'stage2v/model.json'),motion_hashes=motion_hashes,native_pose_records=source_records,existing_regression=read(O/'stage2v/ep01-regression-summary.json'),new_parameters_explicit_zero={k:0 for k in new_controls},mapping_sha256=sha(E/'audit/all-frame-map.json'),background=str(BG),background_sha256=sha(BG),source_basis='R5 production baseline per reviews/alignment-check/decision-final.md; actual Native RGBA captures, all 2160 source PNG hashes rechecked; no model or motion mutations'))
print('SOURCE VERIFIED',len(source_records),flush=True);groups={s['name']:[r for r in mapping if r['segment']==s['name'] and not r['endpoint']] for s in index};segments=[];representatives=[];FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
peaks={'01_breath':['ParamBreath'],'02_neck':['ParamAngleX','ParamAngleY'],'03_shoulders':['ExShoulderPose'],'04_wrists_grip':['ExHandCloseR','ExHandCloseL'],'05_forward_raise':['ExArmFrontR','ExArmFrontL'],'06_elbows':['ExElbowR','ExElbowL'],'07_ankle_pumps':['ExToeUpR','ExToeUpL','ExHeelUpR','ExHeelUpL'],'08_knee_right':['ExKneeR'],'08_knee_left':['ExKneeL'],'09_heel_march':['ExHipLiftR','ExHipLiftL','ExHeelUpR','ExHeelUpL'],'10_cooldown':['ExArmRaiseR','ExArmRaiseL']}
for seg in index:
 images=[];rows=groups[seg['name']];assert len(rows)==seg['preview_frames']
 for r in rows:
  path=C/(seg['name']+'_'+r['pose']+'.png')
  if not path.exists():
   actor=Image.open(lookup[r['model'],r['pose']]['image']).convert('RGBA');canvas=bg.copy();size=1019 if r['model']=='front' else 888;dest=(450,30) if r['model']=='front' else ((503 if r['model']=='right' else 809),98);canvas.alpha_composite(actor.resize((size,size),Image.Resampling.LANCZOS),dest);canvas.convert('RGB').save(path)
  images.append(path)
 keys=peaks.get(seg['name'],[]);scores=[sum(abs(lookup[r['model'],r['pose']]['parameters'].get(k,0)) for k in keys) for r in rows];pick=int(np.argmax(scores)) if max(scores,default=0)>0 else len(rows)//2;representatives.append(dict(segment=seg['name'],global_frame=int(rows[pick]['global_frame']),local_frame=pick,source_pose=rows[pick]['pose'],model=rows[pick]['model']));segments.append((seg,images));print('COMPOSED CLEAN',seg['name'],len(images),flush=True)
def encode(images,path):
 if path.exists():return
 runs=[(p,sum(1 for _ in g)) for p,g in itertools.groupby(images)];lines=['ffconcat version 1.0']
 for p,n in runs:lines.extend(["file '"+p.as_posix()+"'",'option framerate 30',f'duration {n/30:.12f}'])
 lines.extend(["file '"+images[-1].as_posix()+"'",'option framerate 30']);playlist=path.with_suffix('.ffconcat');playlist.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-vf','fps=30','-frames:v',str(len(images)),'-an','-c:v','h264_qsv','-global_quality','18','-look_ahead','0','-pix_fmt','nv12','-movflags','+faststart',str(path)],check=True);print('ENCODED CLEAN',path.name,flush=True)
for seg,images in segments:encode(images,V/(seg['name']+'.mp4'))
playlist=V/'segments.ffconcat';playlist.write_text('ffconcat version 1.0\n'+''.join("file '"+(V/(s['name']+'.mp4')).as_posix()+"'\n" for s,_ in segments),encoding='utf-8',newline='\n');full=V/'ep01-production-1080p-bg-v2.1-b.mp4';subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-an','-c','copy','-movflags','+faststart',str(full)],check=True)
expected=[p for _,imgs in segments for p in imgs];assert len(expected)==18000;rep={r['global_frame']:r for r in representatives};samples=set(range(0,18000,150))|set(rep);quality=[];count=0;frames=[];R=T/'representatives';R.mkdir(exist_ok=True);container=av.open(str(full));st=container.streams.video[0]
for fr in container.decode(video=0):
 if count in samples:
  actual=fr.to_image();a=np.array(actual,dtype=float);b=np.array(Image.open(expected[count]),dtype=float);mse=float(np.mean((a-b)**2));quality.append(dict(frame=count,psnr_db=float(10*np.log10(255**2/max(mse,1e-12)))))
  if count in rep:actual.save(R/(rep[count]['segment']+'.png'));frames.append((rep[count]['segment'],count,actual.resize((384,216))))
 count+=1
assert count==18000;assert st.width==1920 and st.height==1080 and str(st.average_rate) in ('30','30/1');assert len(container.streams.audio)==0
for s in index:assert motion_hashes[s['name']]==dict(can3=sha(E/'motions'/(s['name']+'.can3')),motion3=sha(E/'motions'/(s['name']+'.motion3.json')))
sheet=Image.new('RGB',(384*4,216*4),'#503C28')
for j,(_,_,im) in enumerate(frames):sheet.paste(im,(j%4*384,j//4*216))
sheet.save(T/'representative-contact.png');put(T/'representative-index.json',representatives);put(T/'verification.json',dict(width=st.width,height=st.height,fps=str(st.average_rate),decoded_frames=count,duration_seconds=count/30,audio_streams=0,sha256=sha(full),bytes=full.stat().st_size,minimum_psnr_db=min(r['psnr_db'] for r in quality),decoded_source_comparisons=quality,background_path=str(BG),background_sha256=sha(BG),burned_in_labels=False,extra_overlay_layers=[],diagnostic_foot_inset=False,composition_layers=['approved background v2.1-b','Native model RGBA only'],original_motions_unchanged=True,new_controls={k:0 for k in new_controls}));print('PRODUCTION VERIFIED',count,full.stat().st_size,flush=True)
