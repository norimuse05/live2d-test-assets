import asyncio,json,sys
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-results';U=json.loads((O/'state.json').read_text())['uid']
async def main():
 async with m.client() as s:
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory='trial-b-results/renders/poses-r1',poses=[dict(name='knee_'+str(v).replace('.','_'),parameters={'ExKneeR':v}) for v in [0,7.5,15,22.5,30]],request_id='trialb-poses1-retry',width=1536,height=1536))),flush=True)
asyncio.run(main())
