"""Create independent CAN3 scenes and verify every timeline frame from Native."""
import sys,json,asyncio,copy,bisect
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'ep01-results'
STEPPED={'ExExerciseActive','ExHandCloseR','ExHandCloseL','ExArmArtR','ExArmArtL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
async def main():
 plan=json.loads((O/'motion-plan.json').read_text());out=O/'motions';out.mkdir(exist_ok=True)
 index=[]
 async with m.client() as s:
  states={k:json.loads(p.read_text())['uid'] for k,p in [('front',O/'state.json'),('right',O/'side/right-state.json'),('left',O/'side/left-state.json')]}
  specs={k:{p['id']:p for p in (await m.call(s,'objects',dict(document_uid=u)))['parameters']} for k,u in states.items()}
  required={'ExArmArtR','ExArmArtL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
  assert required<=set(specs['front']),('Missing final art/cover parameters',required-set(specs['front']))
  for seg in plan['segments']:
   splits=[('right',0,900),('left',900,1800)] if seg['name']=='08_knee' else [('front',0,seg['frames']-1)]
   for model,start,end in splits:
    name=seg['name']+('_'+model if model!='front' else '');dest=out/(name+'.can3')
    if dest.exists() and (out/(name+'-verified.json')).exists():
     index.append(json.loads((out/(name+'-verified.json')).read_text()));print('REUSE',name,flush=True);continue
    N=end-start;scene=await m.call(s,'create_animation_scene',dict(model_document_uid=states[model],name=name,fps=30,duration_frames=N+1));aid=scene['document_uid'];tr=scene['model_track_guid'];tracks={}
    for pid,keys in seg['tracks'].items():
     if pid not in specs[model]:continue
     subset=[[0,seg['poses'][start]['parameters'][pid]]]+[[f-start,v] for f,v in keys if start<f<end]+[[N,seg['poses'][end]['parameters'][pid]]]
     tracks[pid]=[[f,round(v,3)] for f,v in subset]
    await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=tr,parameter_id=p,keys=[dict(frame=f,value=v,interpolation='step' if p in STEPPED else 'linear') for f,v in ks]) for p,ks in tracks.items()]))
    actual=[dict(name=f'frame_{f:05d}',parameters={}) for f in range(N+1)];maxerr=0;planerr=0;readback={}
    for pid,keys in tracks.items():
     samples=await m.call(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=tr,parameter_id=pid,frames=list(range(N+1))))
     readback[pid]=samples
     assert len(samples['samples'])==N+1,(name,pid,len(samples['samples']))
     for row in samples['samples']:
      f=row['frame'];v=row['value'];actual[f]['parameters'][pid]=v;j=max(0,min(len(keys)-2,bisect.bisect_right([k[0] for k in keys],f)-1));aa,x=keys[j];bb,y=keys[j+1];expected=(y if f==bb else x) if pid in STEPPED else x+(y-x)*(f-aa)/(bb-aa);maxerr=max(maxerr,abs(v-expected));planerr=max(planerr,abs(v-seg['poses'][f+start]['parameters'][pid]))
     print('SAMPLED',name,pid,flush=True)
    assert maxerr<.0001,(name,maxerr)
    await m.call(s,'save_as_new',dict(document_uid=aid,path=str(dest)))
    motion=out/(name+'.motion3.json');await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=tr,path=str(motion)))
    await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20))
    (out/(name+'-native-samples.json')).write_text(json.dumps(readback))
    (out/(name+'-poses.json')).write_text(json.dumps(actual))
    record=dict(name=name,model=model,label=seg['label'],frames=N+1,preview_frames=N,duration=N/30,global_start=seg['global_start']+start/30,maximum_timeline_error=maxerr,maximum_error_vs_unquantized_plan=planerr,native_key_value_decimals=3,stepped_parameters=sorted(set(tracks)&STEPPED),can3=dest.name,motion3=motion.name,poses=name+'-poses.json')
    (out/(name+'-verified.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2));index.append(record);print('VERIFIED',name,N+1,maxerr,flush=True)
  (out/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
asyncio.run(main())
