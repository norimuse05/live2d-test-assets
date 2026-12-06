import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r2-results';OUT='trial-b-r2-results';U=json.loads((O/'state.json').read_text())['uid']
async def main():
 async with m.client() as s:
  scene=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='TrialB_DIAGNOSTIC_NOT_APPROVED',fps=30,duration_frames=151));aid=scene['document_uid'];track=scene['model_track_guid']
  await m.call(s,'set_timeline_keys',dict(document_uid=aid,track_guid=track,parameter_id='ExKneeR',keys=[dict(frame=f,value=v,interpolation='linear') for f,v in [(0,0),(60,30),(90,30),(150,0)]]))
  print(await m.call(s,'save_as_new',dict(document_uid=aid,path=OUT+'/motions/secchan_trialB_r2_final.can3')),flush=True)
  print(await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=OUT+'/motions/secchan_trialB_r2_final.motion3.json')),flush=True)
  samples=await m.call(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id='ExKneeR',frames=list(range(151))))
  (O/'timeline-samples.json').write_text(json.dumps(samples,indent=2))
  poses=[dict(name=f'frame_{f:03d}',parameters={'ExKneeR':f/2 if f<=60 else 30 if f<=90 else (150-f)/2}) for f in range(151)]
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/sequence-final',poses=poses,request_id='trialb-r2-final-sequence',width=900,height=900))),flush=True)
  geom={}
  rig=json.loads((O/'rig.json').read_text())
  for n,guid in rig['objects'].items():geom[n]=await m.call(s,'object',dict(document_uid=U,object_guid=guid))
  geom['Knee_R_arc']=await m.call(s,'object',dict(document_uid=U,object_guid=rig['knee']))
  (O/'geometry-final.json').write_text(json.dumps(geom))
  print('DIAGNOSTIC COMPLETE; runtime SDK deliberately not exported after material/shape failure',flush=True)
asyncio.run(main())
