import sys,asyncio,json
sys.path.insert(0,r'C:\live2d-test')
import model_work as m
O=m.ROOT/'trial-b-r2-results';OUT='trial-b-r2-results'
async def main():
 async with m.client() as s:
  c=await m.call(s,'connect');assert c['editor_version']=='5.3.04'
  if '--resume' in sys.argv:U=json.loads((O/'state.json').read_text())['uid']
  else:
   d=await m.call(s,'import_psd',dict(path=OUT+'/materials/secchan_trialB_r2_cubism.psd'));U=d['document_uid']
  (O/'state.json').write_text(json.dumps(dict(uid=U)))
  print('IMPORT',U,flush=True)
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r2_step01_import.cmo3')),flush=True)
  d=await m.call(s,'objects',dict(document_uid=U));(O/'objects-import.json').write_text(json.dumps(d,indent=2))
  for o in d['objects']:
   if o['type']=='CArtMeshSource':
    await m.job(s,await m.call(s,'auto_generate_mesh',dict(document_uid=U,object_guid=o['guid'],preset='large')))
    print('MESH',o['name'],flush=True)
  d=await m.call(s,'objects',dict(document_uid=U));geometry={}
  for o in d['objects']:
   if o['type']=='CArtMeshSource':geometry[o['name']]=await m.call(s,'object',dict(document_uid=U,object_guid=o['guid']))
  (O/'geometry-neutral.json').write_text(json.dumps(geometry))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r2_step02_mesh.cmo3')),flush=True)
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/import-v2',poses=[dict(name='neutral',parameters={})],request_id='trialb-r2-import-v2',width=1536,height=1536))),flush=True)
asyncio.run(main())
