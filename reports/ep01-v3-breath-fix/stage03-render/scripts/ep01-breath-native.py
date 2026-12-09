exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
import bisect
STEP={'ExExerciseActive','ExArmArtR','ExArmArtL','ExHandCloseR','ExHandCloseL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
async def main():
 u=read(B/'state.json')['uid'];plan=read(B/'plan.json');out=B/'motions-r2';out.mkdir(exist_ok=True);records=[]
 async with m.client() as s:
  for seg in plan['segments']:
   scene=seg['scene'];planned=read(seg['poses']);keys={}
   for pid in planned[0]['parameters']:
    arr=[]
    for f,p in enumerate(planned):
     arr.append([f,p['parameters'][pid]])
     while len(arr)>=3:
      (a,x),(b,y),(c,z)=arr[-3:]
      if (pid in STEP and x==y==z) or (pid not in STEP and abs(y-(x+(z-x)*(b-a)/(c-a)))<1e-9):arr.pop(-2)
      else:break
    keys[pid]=arr
   st=await m.call(s,'create_animation_scene',dict(model_document_uid=u,name='ep01_v3_2_'+scene,fps=30,duration_frames=seg['preview_frames']+1));aid=st['document_uid'];tr=st['model_track_guid'];put(out/(scene+'-scene.json'),st)
   await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=tr,parameter_id=p,keys=[dict(frame=f,value=v,interpolation='step' if p in STEP else 'linear') for f,v in ks]) for p,ks in keys.items()]));rows=[dict(name=p['name'],parameters={}) for p in planned];error=0
   for pid in keys:
    sampled=await m.call(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=tr,parameter_id=pid,frames=list(range(len(planned)))))
    for a in sampled['samples']:
     f=a['frame'];v=a['value'];rows[f]['parameters'][pid]=v;error=max(error,abs(v-planned[f]['parameters'][pid]))
   assert error<2e-5,(scene,error);dest=out/(scene+'.can3');motion=out/(scene+'.motion3.json');await m.call(s,'save_as_new',dict(document_uid=aid,path=str(dest)));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=tr,path=str(motion)));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(out/(scene+'-poses.json'),rows);records.append(dict(seg,can3=str(dest),motion3=str(motion),maximum_native_readback_error=error));print('NATIVE BREATH MOTION',scene,len(rows),error,flush=True)
  put(out/'index.json',records)
  poses=[];rows=read(out/'01_breath-poses.json');start=621
  switches={f for f in range(start+1,start+241) if rows[f]['parameters']['ExExerciseActive']!=rows[f-1]['parameters']['ExExerciseActive']};frames=set(range(start,start+241,10))|switches|{f-1 for f in switches}
  for f in sorted(frames):poses.append(dict(name=f'f{f:04d}',parameters=rows[f]['parameters']))
  await render(s,u,B/'cycle-probe-r2',poses,size=1024);await m.call(s,'release_renderers',dict(document_uid=u));sheet=Image.new('RGB',(320*7,340*5),'#F7F3E9');font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',13)
  for i,p in enumerate(poses):
   im=composite(Image.open(B/'cycle-probe-r2'/(p['name']+'.png')),'#F7F3E9').resize((320,320));sheet.paste(im,(i%7*320,i//7*340));ImageDraw.Draw(sheet).text((i%7*320+5,i//7*340+320),p['name'],font=font,fill='#2F4230')
  sheet.save(B/'cycle-probe-contact-r2.png');print('BREATH CYCLE PROBE READY',flush=True)
asyncio.run(main())
