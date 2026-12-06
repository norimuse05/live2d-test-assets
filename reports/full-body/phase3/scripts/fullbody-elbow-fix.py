import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig.json').read_text())
async def main():
 async with m.client() as s:
  for side in ['r','l']:
   g=rig['objects']['forearm_'+side];o=await m.call(s,'object',dict(document_uid=U,object_guid=g));ref=np.array(o['forms'][0]['positions']).reshape(-1,2);r=np.linalg.norm(ref,axis=1);weight=np.clip((10-ref[:,1])/25,0,1);target=55+10*(1-np.exp(-np.maximum(0,r-55)/30));factor=np.where(r>55,target/np.maximum(r,.01),1);proposal=ref*(1-(1-factor)*weight)[:,None]
   pid='ExElbow'+side.upper();kd=await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=g,parameter_id=pid,values=[0,7.5,15,22.5,30]))
   for f in kd['forms']:
    t=f['keys'][0][pid]/30;q=ref+(proposal-ref)*t;await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=q.reshape(-1).tolist(),compact=True))
  poses=[dict(name='elbow_'+side+'_'+str(v),parameters={'ExElbow'+side:v}) for side in ['R','L'] for v in [0,15,30]]
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/elbow-fix',poses=poses,request_id='fullbody-elbow-fix',width=896,height=896))),flush=True)
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_fullbody_step12_elbow.cmo3')),flush=True)
asyncio.run(main())
