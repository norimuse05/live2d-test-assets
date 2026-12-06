import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r3-results';OUT='trial-b-r3-results';U=json.loads((O/'state.json').read_text())['uid']
async def main():
 async with m.client() as s:
  atlas=await m.call(s,'edit_texture_atlas',dict(document_uid=U,action='create_page',name='trialB_final_1to1',width=4096,height=4096));page=atlas['pages'][-1]['guid'];x=8;placements=[]
  for mat in atlas['unplaced_materials']:
   assert mat['height']+16<=4096;placements.append(dict(page_guid=page,material_guid=mat['guid'],x=x,y=8,rotation=0));x+=mat['width']+8
  assert x<=4096,x
  print('ATLAS',[(mat['name'],mat['width'],mat['height']) for mat in atlas['unplaced_materials']],flush=True)
  await m.call(s,'edit_texture_atlas',dict(document_uid=U,action='place',placements=placements))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r3_step06_atlas.cmo3')),flush=True)
  result=await m.job(s,await m.call(s,'export_runtime_model',dict(document_uid=U,directory=OUT+'/sdk',name='secchan_trialB_r3',execution='job',request_id='trialb-r3-sdk')))
  (O/'sdk-export-result.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
  scene=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='TrialB_KneeR_5sec',fps=30,duration_frames=151));aid=scene['document_uid'];track=scene['model_track_guid']
  await m.call(s,'set_timeline_keys',dict(document_uid=aid,track_guid=track,parameter_id='ExKneeR',keys=[dict(frame=f,value=v,interpolation='linear') for f,v in [(0,0),(60,30),(90,30),(150,0)]]))
  await m.call(s,'edit_animation_scene',dict(document_uid=aid,patch=dict(duration_frames=150,loop=True,fade_in_seconds=0,fade_out_seconds=0)))
  print(await m.call(s,'save_as_new',dict(document_uid=aid,path=OUT+'/motions/secchan_trialB_r3_5sec.can3')),flush=True)
  print(await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=OUT+'/sdk/secchan_trialB_r3.motion3.json')),flush=True)
  samples=await m.call(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id='ExKneeR',frames=list(range(151))));(O/'timeline-samples.json').write_text(json.dumps(samples,indent=2))
  (O/'animation-state.json').write_text(json.dumps(dict(uid=aid,track=track)))
  poses=[dict(name=f'frame_{f:03d}',parameters={'ExKneeR':f/2 if f<=60 else 30 if f<=90 else (150-f)/2}) for f in range(151)]
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/final',poses=poses,request_id='trialb-r3-final',width=900,height=900))),flush=True)
  geometry={}
  for o in (await m.call(s,'objects',dict(document_uid=U)))['objects']:
   if o['type']=='CArtMeshSource':geometry[o['guid']]=await m.call(s,'object',dict(document_uid=U,object_guid=o['guid']))
  (O/'geometry-final.json').write_text(json.dumps(geometry))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/secchan_trialB_r3_final.cmo3')),flush=True)
asyncio.run(main())
