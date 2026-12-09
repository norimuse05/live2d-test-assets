exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
import itertools
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
V=B/'video';A=B/'audit';A.mkdir(exist_ok=True);segments=read(B/'segments-used.json');oldpath=REPO/'reports/ep01-v3-retiming/ep01-v3-retimed-1080p-bg-v2.1-b.mp4';newpath=V/'ep01-v3-2-retimed-1080p.mp4';old=av.open(str(oldpath));new=av.open(str(newpath));st=new.streams.video[0];assert st.width==1920 and st.height==1080 and str(st.average_rate) in ('30','30/1') and len(new.streams.audio)==0
hashes={s['scene']:dict(old=hashlib.sha256(),new=hashlib.sha256(),frames=0,mismatches=[]) for s in segments if not s['newly_rendered']};j=0;count=0;sample_psnr=[];expected=read(B/'composed-frame-map.json');sample={round((s['start_seconds']+t)*30):(s['scene'],round(t*30)) for s in segments if s['newly_rendered'] for t in [0,s['seconds']/2,s['seconds']-.1]};changed_peaks={3291:'01-breath-inhale-peak',3411:'01-breath-exhale-end',16470:'cooldown-inhale-peak'}
for f,(a,b) in enumerate(itertools.zip_longest(old.decode(video=0),new.decode(video=0))):
 assert a is not None and b is not None,'Frame count differs'
 while f>=round((segments[j]['start_seconds']+segments[j]['seconds'])*30):j+=1
 seg=segments[j]
 if not seg['newly_rendered']:
  # Compare all visible luma and chroma bytes, removing decoder stride padding via PyAV packing.
  x=a.to_ndarray(format='yuv420p').tobytes();y=b.to_ndarray(format='yuv420p').tobytes();r=hashes[seg['scene']];r['old'].update(x);r['new'].update(y);r['frames']+=1
  if x!=y and len(r['mismatches'])<20:r['mismatches'].append(f)
 if f in sample:
  scene,local=sample[f];x=np.asarray(b.to_image(),dtype=float);y=np.asarray(Image.open(expected[scene][local]).convert('RGB'),dtype=float);mse=float(np.mean((x-y)**2));psnr=float(10*np.log10(255**2/max(mse,1e-12)));assert psnr>40;(sample_psnr.append(dict(global_frame=f,scene=scene,local_frame=local,psnr_db=psnr)))
 if f in changed_peaks:b.to_image().save(B/'evidence'/(changed_peaks[f]+'-from-full.png'))
 count=f+1
 if count%1800==0:print('FULL VIDEO CHECK',count,18120,flush=True)
assert count==18120;assert abs(float(new.duration)/1e6-604)<.04;old.close();new.close();proof=[]
for scene,r in hashes.items():
 x=r['old'].hexdigest();y=r['new'].hexdigest();proof.append(dict(scene=scene,frames=r['frames'],old_decoded_yuv_sha256=x,new_decoded_yuv_sha256=y,identical=x==y,mismatch_global_frames=r['mismatches']));assert x==y and not r['mismatches'],(scene,r['mismatches'])
put(A/'other-segments-pixel-identity.json',dict(method='Every decoded YUV420 visible pixel byte, including all chroma planes; ordered SHA256 per unchanged segment in old and new full604-second videos',compared_frames=sum(r['frames'] for r in proof),all_11_segments_identical=True,segments=proof));put(A/'full-video-verification.json',dict(frames=count,seconds=604,width=1920,height=1080,fps=30,audio_streams=0,sha256=sha(newpath),bytes=newpath.stat().st_size,sampled_native_comparisons=sample_psnr,minimum_psnr_db=min(r['psnr_db'] for r in sample_psnr),no_inspection_labels_baked=True,background='v2.1-b'))
clip_checks=[]
for name,frames in [('01_breath.mp4',1530),('10_cooldown.mp4',1110),('01_breath-one-cycle-1080p.mp4',240)]:
 c=av.open(str(V/name));st=c.streams.video[0];n=sum(1 for _ in c.decode(video=0));assert n==frames and (st.width,st.height)==(1920,1080) and str(st.average_rate) in ('30','30/1') and len(c.streams.audio)==0;clip_checks.append(dict(file=name,frames=n,seconds=n/30,sha256=sha(V/name)));c.close()
put(A/'clip-verification.json',clip_checks);plan=read(B/'plan.json');assert sha(oldpath)==plan['main_sha256'];assert sha(REPO/'refs/background/bg-livingroom-v2.1-b.png')==plan['background_sha256'];source=read(B/'state.json');assert sha(source['source'])==source['sha256'];put(A/'source-preservation.json',dict(original_main_sha256=plan['main_sha256'],original_R7_sha256=source['sha256'],background_sha256=plan['background_sha256'],unchanged_source_segments=plan['other_segments'],all_original_files_unchanged=True));print('BREATH FULL VERIFIED',count,'unchanged',sum(r['frames'] for r in proof),flush=True)
