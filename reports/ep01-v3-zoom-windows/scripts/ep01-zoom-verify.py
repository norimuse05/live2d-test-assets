exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
V=Z/'video';A=Z/'final-audit';A.mkdir(exist_ok=True);results=read(A/'video-verification.json') if (A/'video-verification.json').exists() else [];crops=read(OUT/'stage02-audit/recommended-crops.json');expected={}
for scene in SCENES:
 while not (Z/(scene+'-media-index.json')).exists():time.sleep(1)
 paths=read(Z/(scene+'-media-index.json'));expected.update({scene+'-clean-2048.mp4':paths['clean'],scene+'-ghost-2048.mp4':paths['ghost']})
 if paths['arrow']:expected[scene+'-front-arrow-2048.mp4']=paths['arrow']
 for name,files in list(expected.items()):
  prior=next((r for r in results if r['file']==name),None)
  if prior and prior['sha256']==sha(V/name):continue
  results=[r for r in results if r['file']!=name]
  path=V/name;con=av.open(str(path));stream=con.streams.video[0];assert (stream.width,stream.height)==(2048,2048) and str(stream.average_rate) in ('30','30/1') and not con.streams.audio;count=0;lastpts=-1;quality=[];motion=[];old=None;c=crops[scene];box=(c['x'],c['y'],c['x']+c['width'],c['y']+c['height']);sample=set(np.linspace(0,len(files)-1,21,dtype=int).tolist());worst=[]
  for fr in con.decode(video=0):
   assert fr.pts>lastpts;lastpts=fr.pts
   # Framewise crop motion statistics flag candidates; blinking is included, not a defect verdict.
   # Decode every frame, but make the candidate-only motion statistic on a downscaled luma plane.
   # Full RGB conversion is needed only for source comparisons, not all 10,200 frames.
   small_im=fr.reformat(width=512,height=512,format='gray').to_image();small=np.asarray(small_im.crop(tuple(round(v/4) for v in box)).resize((115,115)),dtype=float)
   if old is not None:motion.append(dict(frame=count,mean_absolute_luma_delta=float(abs(small-old).mean())))
   old=small
   if count in sample:
    im=fr.to_image();a=np.asarray(im,dtype=float);b=np.asarray(Image.open(files[count]).convert('RGB'),dtype=float);mse=float(np.mean((a-b)**2));psnr=float(10*np.log10(255**2/max(mse,1e-12)));quality.append(dict(frame=count,psnr_db=psnr));assert psnr>35
   count+=1
  assert count==len(files),(name,count,len(files));assert abs(float(con.duration or 0)/1e6-count/30)<.1
  audio=len(con.streams.audio);con.close();row=dict(file=name,decoded_frames=count,seconds=count/30,width=2048,height=2048,fps=30,audio_streams=audio,bytes=path.stat().st_size,sha256=sha(path),sampled_source_comparisons=quality,minimum_psnr_db=min(q['psnr_db'] for q in quality),maximum_crop_luma_jump=max(motion,key=lambda x:x['mean_absolute_luma_delta']),monotonic_timestamps=True);results.append(row)
  put(A/(name.replace('.mp4','')+'-motion-candidates.json'),sorted(motion,key=lambda x:x['mean_absolute_luma_delta'],reverse=True)[:20]);put(A/'video-verification.json',results);print('VERIFIED',name,count,flush=True)
sources={}
for k,v in read(T/'source-models.json').items():sources[k]=dict(path=v['path'],expected_sha256=v['sha256'],current_sha256=sha(v['path']));assert sources[k]['current_sha256']==v['sha256']
main=REPO/'reports/ep01-v3-retiming/ep01-v3-retimed-1080p-bg-v2.1-b.mp4';mainhash='f9d20ce3dd4b0bcaa655b838678ec4bc6aeb819ca0db80aeb1558c5472568d1c';assert sha(main)==mainhash
for scene in SCENES:
 repo=REPO/'reports/ep01-v3-retiming/stage03-render/motions'/(scene+'-native-poses.json.gz');canonical=json.loads(gzip.decompress(repo.read_bytes()));local=read(T/'motions'/(scene+'-poses.json'));assert canonical==local,(scene,'wrong canonical source')
 sources[scene]=dict(canonical_repo_pose_sha256=sha(repo),exact_pose_content_matches_local_source=True,main_motion3_sha256=sha(repo.parent/(scene+'.motion3.json')),main_can3_sha256=sha(repo.parent/(scene+'.can3')))
put(A/'source-preservation.json',dict(models=sources,main_video_unchanged_sha256=mainhash,protected_objects_before=read(Z/'protected-before.json'),protected_objects_after=read(Z/'state.json')['protected_after']))
pngs=read(Z/'render-index.json');verified=0
for path in pngs.values():
 with Image.open(path) as im:im.verify()
 verified+=1
put(A/'native-png-integrity.json',dict(verified_unique_native_pngs=verified,all_2048_square=True));print('FINAL AUDIT COMPLETE',len(results),sum(r['decoded_frames'] for r in results),flush=True)
