exec(open('tmp/ep04-common.py',encoding='utf-8').read())
async def main():
 B.mkdir(exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
 async with m.client() as s:
  st=await raw(s,'status',dict(lightweight=True));assert st['editor_version']=='5.3.04';put(B/'editor.json',st)
  inv=await raw(s,'objects',dict(document_uid=U));put(B/'inventory.json',inv)
  objs={o['name']:o for o in inv['objects']}
  base=read(Path(r'C:\live2d-test\ep01-v3-breath-fix\motions-r2\01_breath-poses.json'))[621]['parameters']
  base.update(ParamAngleX=0,ParamAngleY=0,ParamAngleZ=0,ParamBodyAngleX=0,ParamBreath=0,ExTorsoTwist=0,ExTorsoSideBend=0,ExShoulderShrug=0,ExTwistFaceDetail=0)
  put(B/'base.json',base)
  poses=[dict(name='neutral_lap',parameters=base)]
  for v in [0,9,18,24,27,30]:
   poses.append(dict(name=f'stretch_{v:02d}',parameters=dict(base,ExHandsLap=0,ExExerciseActive=0,ExArmRaiseR=v,ExArmRaiseL=v,ExElbowR=0,ExElbowL=0)))
  for march in [.15,.3,.5]:
   for a in [-15,0,15]:poses.append(dict(name=f'foot_m{round(march*100):02d}_a{a+15:02d}',parameters=dict(base,ExMarchR=march,ExAnkleR=a)))
  put(B/'probe-poses.json',poses)
  await render(s,U,B/'probe',poses,1024);await m.call(s,'release_renderers',dict(document_uid=U))
  sheet(poses,B/'probe',B/'probe-contact.png')
  for n in ['foot_r','foot_l','shin_r','shin_l','Ankle_R','March_hip_R']:
   o=await raw(s,'object',dict(document_uid=U,object_guid=objs[n]['guid']));put(B/'objects'/(n+'.json'),o)
   if n=='foot_r':
    meta=await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=o['guid'],path=str(B/'foot_r.png')));put(B/'foot_r-texture-meta.json',meta)
  print('EP04 PROBE',len(poses),sha(SOURCE),flush=True)
asyncio.run(main())
