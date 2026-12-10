exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
async def main():
 B.mkdir(exist_ok=True)
 async with m.client() as s:
  prior=await raw(s,'status',dict(lightweight=True));put(B/'editor-before.json',prior)
  await raw(s,'open_project',dict(path=str(SOURCE3),wait_seconds=20));st=await raw(s,'status',dict(lightweight=True));u=st['current_document_uid'];put(B/'document.json',dict(document_uid=u,source=str(SOURCE3),source_sha256=sha(SOURCE3),editor=st));print('DOCUMENT',u,'SOURCE',sha(SOURCE3),flush=True)
  await m.call(s,'save_as_new',dict(document_uid=u,path=str(B/'secchan_step01_step3_copy.cmo3')))
  inv=await raw(s,'objects',dict(document_uid=u));put(B/'inventory.json',inv);d={o['name']:o for o in inv['objects']};ns=['upperarm_r','upperarm_l','Ep01_polish_upperarm_r','Ep01_polish_upperarm_l','EP04_existing_sleeve_cap_front_r','EP04_existing_sleeve_cap_front_l','cardigan_front_r','cardigan_front_l','cardigan_shoulder_patch_r','cardigan_shoulder_patch_l','neck','face','glasses','pelvis','thigh_r','thigh_l','foot_r','foot_l','shirt_torso'];ns=[n for n in ns if n in d]
  for n in ns:put(B/'before'/(n+'.json'),await raw(s,'object',dict(document_uid=u,object_guid=d[n]['guid'])))
  print('TARGETS',ns,'SHOULDER',[o for o in inv['objects'] if 'ShoulderShrug' in o['name']],flush=True)
  ps=[];peak=read(STEP3/'poses.json')[120]['parameters']
  for v in [0,.25,.4,.6]:ps.append(dict(name=f'peak_s{round(v*100):02d}',parameters=dict(peak,ExShoulderShrug=v)))
  ps.append(dict(name='peak_s40_breath30',parameters=dict(peak,ExShoulderShrug=.4,ParamBreath=.3)))
  for a in [22,24,26]:ps.append(dict(name=f'band_{a}_s40',parameters=dict(peak,ExArmRaiseR=a,ExArmRaiseL=a,ExShoulderShrug=.4)))
  await render(s,u,B/'probe',ps,1024);await m.call(s,'release_renderers',dict(document_uid=u));put(B/'probe-poses.json',ps);sheet2([(p['name'],Image.open(B/'probe'/(p['name']+'.png'))) for p in ps],B/'probe-contact.png',4)
  ev=await raw(s,'evaluate',dict(document_uid=u,object_guids=[d[n]['guid'] for n in ns],poses=ps,base_pose='default'));put(B/'probe-geometry.json',ev);print('PROBE COMPLETE',len(ps),flush=True)
asyncio.run(main())
