exec(open('tmp/ep01-v3-common.py',encoding='utf-8').read())
import bisect
T=Path(r'C:\live2d-test\ep01-v3-retiming');P=read(T/'plan.json');STEP={'ExExerciseActive','ExHandCloseR','ExHandCloseL','ExArmArtR','ExArmArtL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
async def main():
 out=T/'motions';out.mkdir(exist_ok=True);index=[]
 async with m.client() as s:
  if not (T/'states.json').exists():
   connected=await m.call(s,'connect',{});print('EDITOR CONNECTED',connected.get('editor_version'),flush=True)
  state=T/'states.json'
  if state.exists():states=read(state)
  else:
   states={}
   paths=dict(front=REPO/'reports/model-round2/final-A-R7/secchan_round2_R7.cmo3',right=O/'stage1r3/secchan_round2_step01_color_right.cmo3',left=O/'stage1r3/secchan_round2_step01_color_left.cmo3')
   for k,p in paths.items():states[k]=(await m.call(s,'open_project',dict(path=str(p),wait_seconds=20)))['document_uid']
   put(state,states);put(T/'source-models.json',{k:dict(path=str(p),sha256=sha(p),uid=states[k]) for k,p in paths.items()})
  specs={k:{p['id'] for p in (await m.call(s,'objects',dict(document_uid=u)))['parameters']} for k,u in states.items()}
  for seg in P['segments']:
   name=seg['name'];rec=out/(name+'-verified.json')
   if rec.exists():index.append(read(rec));print('REUSE MOTION',name,flush=True);continue
   model=seg['model'];N=seg['preview_frames'];scene=await m.call(s,'create_animation_scene',dict(model_document_uid=states[model],name='ep01_v3_'+name,fps=30,duration_frames=N+1));aid=scene['document_uid'];tr=scene['model_track_guid'];tracks={pid:ks for pid,ks in seg['tracks'].items() if pid in specs[model]};put(out/(name+'-scene-state.json'),scene)
   await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=tr,parameter_id=p,keys=[dict(frame=f,value=v,interpolation='step' if p in STEP else 'linear') for f,v in ks]) for p,ks in tracks.items()]));actual=[dict(name=f'frame_{f:05d}',parameters={}) for f in range(N+1)];maxerr=0
   for pid,keys in tracks.items():
    data=await m.call(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=tr,parameter_id=pid,frames=list(range(N+1))))
    for row in data['samples']:
     f=row['frame'];v=row['value'];j=max(0,min(len(keys)-2,bisect.bisect_right([k[0] for k in keys],f)-1));a,x=keys[j];b,y=keys[j+1];expect=(y if f==b else x) if pid in STEP else x+(y-x)*(f-a)/(b-a);maxerr=max(maxerr,abs(v-expect));actual[f]['parameters'][pid]=v
   assert maxerr<2e-5,(name,maxerr);dest=out/(name+'.can3');await m.call(s,'save_as_new',dict(document_uid=aid,path=str(dest)));motion=out/(name+'.motion3.json');await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=tr,path=str(motion)));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(out/(name+'-poses.json'),actual);row={k:seg[k] for k in ['name','model','duration','global_start','preview_frames','frames','events']};row.update(can3=dest.name,motion3=motion.name,poses=name+'-poses.json',can3_sha256=sha(dest),motion3_sha256=sha(motion),maximum_readback_error=maxerr);put(rec,row);index.append(row);print('NATIVE MOTION VERIFIED',name,N+1,maxerr,flush=True)
  put(out/'index.json',index);print('ALL NATIVE MOTIONS READY',flush=True)
asyncio.run(main())
