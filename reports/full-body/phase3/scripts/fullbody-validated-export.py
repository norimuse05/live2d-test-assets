import sys,json,asyncio,shutil
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];specs=json.loads((O/'parameters.json').read_text());motion=json.loads((O/'sdk-r3/secchan_fullbody_check.motion3.json').read_text())
async def main():
 async with m.client() as s:
  if not (O/'sdk-validated/secchan_fullbody.moc3').exists():print(await m.job(s,await m.call(s,'export_runtime_model',dict(document_uid=U,directory=OUT+'/sdk-validated',name='secchan_fullbody',execution='job',request_id='fullbody-validated-sdk'))),flush=True)
  geometry={}
  for o in (await m.call(s,'objects',dict(document_uid=U)))['objects']:
   if o['type']=='CArtMeshSource':geometry[o['guid']]=await m.call(s,'object',dict(document_uid=U,object_guid=o['guid']))
  (O/'geometry-validated.json').write_text(json.dumps(geometry))
  first=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='Check_10sec',fps=30,duration_frames=301));aid=first['document_uid'];track=first['model_track_guid']
  for c in motion['Curves']:
   a=c['Segments'];points=[(a[0],a[1])]+[(a[i+1],a[i+2]) for i in range(2,len(a),3)]
   await m.call(s,'set_timeline_keys',dict(document_uid=aid,track_guid=track,parameter_id=c['Id'],keys=[dict(frame=round(t*30),value=v,interpolation='linear') for t,v in points]))
  print(await m.call(s,'save_as_new',dict(document_uid=aid,path=OUT+'/motions-validated/secchan_fullbody_check_10sec.can3')),flush=True)
  for sp in specs:
   scene=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='Test_'+sp['id'],fps=30,duration_frames=151));tr=scene['model_track_guid'];case=scene['document_uid']
   await m.call(s,'set_timeline_keys',dict(document_uid=case,track_guid=tr,parameter_id=sp['id'],keys=[dict(frame=f,value=v,interpolation='linear') for f,v in [(0,0),(60,sp['maximum']),(90,sp['maximum']),(150,0)]]))
   await m.call(s,'save_as_new',dict(document_uid=case,path=OUT+'/motions-validated/test_'+sp['id']+'.can3'))
   print('SCENE',sp['id'],flush=True)
  for p in (O/'sdk-r3').glob('*.motion3.json'):shutil.copy2(p,O/'sdk-validated'/p.name)
  mp=O/'sdk-validated/secchan_fullbody.model3.json';d=json.loads(mp.read_text());d['FileReferences']['Motions']=json.loads((O/'sdk-r3/secchan_fullbody.model3.json').read_text())['FileReferences']['Motions'];mp.write_text(json.dumps(d,indent=2))
  poses=json.loads((O/'sequence-final-parameters.json').read_text())
  for side in ['R','L']:
   for f in range(151):poses.append(dict(name=f'frame_{len(poses):03d}',parameters={'ExElbow'+side:f/2 if f<=60 else 30 if f<=90 else (150-f)/2}))
  (O/'audit-validated-parameters.json').write_text(json.dumps(poses))
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/validated-checks',poses=json.loads((O/'sequence-final-parameters.json').read_text())[:1]+[dict(name='key_'+str(f),parameters=json.loads((O/'sequence-final-parameters.json').read_text())[f]['parameters']) for f in [90,159,177,252,300]],request_id='fullbody-validated-checks',width=896,height=896))),flush=True)
asyncio.run(main())
