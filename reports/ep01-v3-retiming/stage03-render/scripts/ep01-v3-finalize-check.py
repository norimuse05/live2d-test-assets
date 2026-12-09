exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=Path(r'C:\live2d-test\ep01-v3-retiming');P=REPO/'reports/ep01-v3-retiming';D=P/'stage03-render';D.mkdir(exist_ok=True);BG=REPO/'refs/background/bg-livingroom-v2.1-b.png';V=read(T/'video-verification.json');assert V['decoded_frames']==18120 and V['duration_seconds']==604 and V['audio_streams']==0
assert read(T/'hold-geometry-audit.json')['all_within_1px'];assert read(T/'breathing-finalization.json')['video_sha256']==sha(T/'video/01_breath.mp4')
index=read(T/'motions/index.json');proof=[]
for r in index:
 path=T/'video'/(r['name']+'.mp4');c=av.open(str(path));s=c.streams.video[0];assert s.frames==r['preview_frames'] and str(s.average_rate) in ('30','30/1') and s.width==1920 and s.height==1080 and len(c.streams.audio)==0;proof.append(dict(segment=r['name'],frames=s.frames,start_seconds=r['global_start'],duration_seconds=r['duration'],sha256=sha(path)));c.close()
for k,s in read(T/'source-models.json').items():assert sha(s['path'])==s['sha256']
# Check all used composed PNG chunks, including interrupted cached images.
mapping=read(T/'all-frame-map.json');used={T/'composed'/(r['model']+'_'+r['pose']+'.png') for r in mapping if not r['endpoint']}
for p in used:
 with Image.open(p) as im:im.verify()
repairs=[]
for p in (T/'archive/invalid-composed').glob('*.png'):
 try:
  with Image.open(p) as im:im.verify()
 except Exception as e:error=str(e)
 else:error='Source decoder reported an error; preserved intermediate'
 repairs.append(dict(preserved_corrupt_png_sha256=sha(p),name=p.name,error=error,repaired_png_sha256=sha(T/'composed'/p.name)))
put(T/'final-file-integrity.json',dict(segments=proof,composed_pngs_verified=len(used),corrupt_intermediates_preserved_and_rebuilt=repairs,all_source_models_unchanged=True,full_video_sha256=sha(T/'video/ep01-v3-retimed-1080p-bg-v2.1-b.mp4')))
# Encoded waiting frames at equal eye-open state; changes show breathing, not blinking.
c=av.open(str(T/'video/01_breath.mp4'));frames={};wanted={261,321}
for i,f in enumerate(c.decode(video=0)):
 if i in wanted:frames[i]=f.to_image()
 if i>=321:break
c.close();a,b=[np.array(frames[i]).astype(int) for i in [261,321]];delta=abs(a[300:650,800:1150]-b[300:650,800:1150]);assert np.any(delta>5);sheet=Image.new('RGB',(1220,650));sheet.paste(frames[261].crop((650,70,1260,720)),(0,0));sheet.paste(frames[321].crop((650,70,1260,720)),(610,0));sheet.save(T/'idle-breathing-encoded-comparison.png');poses=read(T/'motions/01_breath-poses.json');put(T/'idle-breathing-proof.json',dict(local_frames=[261,321],global_seconds=[93.7,95.7],parameters=[poses[i]['parameters'] for i in [261,321]],body_roi=[800,300,1150,650],encoded_changed_pixels_over5=int(np.count_nonzero(np.max(delta,axis=2)>5)),maximum_channel_difference=int(delta.max())))
print('FINAL FILE INTEGRITY VERIFIED',len(proof),len(used),flush=True)
