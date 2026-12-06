import asyncio,json,sys
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r3-results';OUT='trial-b-r3-results';ribbon=json.loads((O/'ribbon.json').read_text())
async def main():
 async with m.client() as s:
  c=await m.call(s,'connect');assert c['editor_version']=='5.3.04'
  if '--resume' in sys.argv:U=json.loads((O/'state.json').read_text())['uid']
  else:
   d=await m.call(s,'import_psd',dict(path=OUT+'/materials/secchan_trialB_r3_geometry.psd'));U=d['document_uid'];(O/'state.json').write_text(json.dumps(dict(uid=U)))
  print('IMPORTED',U,flush=True)
  objs={o['name']:o for o in (await m.call(s,'objects',dict(document_uid=U)))['objects']}
  if '--resume' not in sys.argv:await m.job(s,await m.call(s,'auto_generate_mesh',dict(document_uid=U,object_guid=objs['static_body']['guid'],preset='large')))
  g=objs['leg_r']['guid'];args=dict(document_uid=U,object_guid=g,positions=ribbon['source_positions'],indices=ribbon['indices'])
  if '--resume' not in sys.argv:
   await m.call(s,'set_mesh_topology',dict(**args,preflight=True));await m.call(s,'set_mesh_topology',args)
  print('TOPOLOGY',ribbon['audit'],flush=True)
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r3_step01_connected_source.cmo3')),flush=True)
  await m.call(s,'create_parameter',dict(document_uid=U,id='ExKneeR',name='右膝伸展',minimum=0,maximum=30,default_value=0))
  keys=await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=g,parameter_id='ExKneeR',values=[float(k) for k in ribbon['keyforms']]))
  for f in keys['forms']:
   v=f['keys'][0]['ExKneeR'];p=ribbon['keyforms'][str(float(v))];await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=p,compact=True))
  (O/'rig.json').write_text(json.dumps(dict(uid=U,objects={n:o['guid'] for n,o in objs.items()})))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r3_step02_pose_shapes.cmo3')),flush=True)
  geometry={n:await m.call(s,'object',dict(document_uid=U,object_guid=o['guid'])) for n,o in objs.items()};(O/'geometry.json').write_text(json.dumps(geometry))
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/geometry',poses=[dict(name='knee_'+str(v),parameters={'ExKneeR':v}) for v in [0,10,15,20,30]],request_id='trialb-r3-geometry',width=1536,height=1536))),flush=True)
asyncio.run(main())
