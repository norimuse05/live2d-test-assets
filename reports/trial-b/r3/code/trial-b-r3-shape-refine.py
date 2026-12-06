import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r3-results';OUT='trial-b-r3-results';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig.json').read_text());rib=json.loads((O/'ribbon.json').read_text())
async def main():
 async with m.client() as s:
  g=rig['objects']['leg_r'];o=await m.call(s,'object',dict(document_uid=U,object_guid=g))
  for f in o['forms']:
   v=f['keys'][0]['ExKneeR'];await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=rib['keyforms'][str(float(v))],compact=True))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r3_step03_smooth_knee.cmo3')),flush=True)
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/smooth',poses=[dict(name='knee_'+str(v),parameters={'ExKneeR':v}) for v in [0,15,30]],request_id='trialb-r3-smooth',width=1536,height=1536))),flush=True)
asyncio.run(main())
