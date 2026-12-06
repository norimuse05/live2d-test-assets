import sys,json,math,asyncio,shutil
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];an=json.loads((O/'animation-state.json').read_text());poses=json.loads((O/'sequence-parameters.json').read_text());keys=[(f,(1-math.cos(f/150*2*math.pi))/2) for f in range(0,301,10)]
for pose in poses:
 f=int(pose['name'].split('_')[1]);k=min(29,f//10);t=(f-keys[k][0])/10;pose['parameters']['ParamBreath']=keys[k][1]*(1-t)+keys[k+1][1]*t
(O/'sequence-final-parameters.json').write_text(json.dumps(poses,indent=2))
async def main():
 async with m.client() as s:
  await m.call(s,'set_timeline_keys',dict(document_uid=an['uid'],track_guid=an['track'],parameter_id='ParamBreath',keys=[dict(frame=f,value=v,interpolation='linear') for f,v in keys]))
  await m.call(s,'save_as_new',dict(document_uid=an['uid'],path=OUT+'/motions-r3/secchan_fullbody_check_10sec_validated.can3'))
  await m.call(s,'export_motion3',dict(document_uid=an['uid'],track_guid=an['track'],path=OUT+'/motions-r3/secchan_fullbody_check_native_final.motion3.json'))
  shutil.copy2(O/'motions-r3/secchan_fullbody_check_native_final.motion3.json',O/'sdk-r3/secchan_fullbody_check.motion3.json')
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/sequence-final',poses=poses,request_id='fullbody-final-sequence',width=896,height=896))),flush=True)
asyncio.run(main())
