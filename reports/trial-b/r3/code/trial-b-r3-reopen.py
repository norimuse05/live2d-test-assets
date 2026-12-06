import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image
import numpy as np
O=m.ROOT/'trial-b-r3-results';old=json.loads((O/'state.json').read_text())['uid']
async def main():
 async with m.client() as s:
  print('CLOSE',await m.call(s,'close_saved',dict(document_uid=old)),flush=True)
  d=await m.call(s,'open_project',dict(path='trial-b-r3-results/secchan_trialB_r3_final.cmo3',wait_seconds=2));print('OPEN',str(d)[:500],flush=True)
  status=await m.call(s,'status');docs=[d for d in status['documents'] if str(d.get('file','')).replace('\\','/').endswith('/secchan_trialB_r3_final.cmo3')];assert len(docs)==1,docs;U=docs[0]['document_uid']
  (O/'reopened-state.json').write_text(json.dumps(dict(uid=U)))
  (O/'state.json').write_text(json.dumps(dict(uid=U)))
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory='trial-b-r3-results/renders/reopened',poses=[dict(name='knee_'+str(v),parameters={'ExKneeR':v}) for v in [0,15,30]],request_id='trialb-r3-reopened',width=900,height=900))),flush=True)
  result=[]
  for v,f in [(0,0),(15,30),(30,60)]:
   a=np.array(Image.open(O/'renders/final'/f'frame_{f:03d}.png').convert('RGBA'));b=np.array(Image.open(O/'renders/reopened'/f'knee_{v}.png').convert('RGBA'));delta=np.abs(a.astype('int16')-b.astype('int16'))
   result.append(dict(parameter=v,changed_rgba_pixels=int(np.any(delta,axis=2).sum()),max_channel_difference=int(delta.max())))
  report=dict(saved_model_reopened=True,editor_version=status.get('editor_version'),comparisons=result);(O/'reopen-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
asyncio.run(main())
