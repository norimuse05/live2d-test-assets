exec(open('tmp/ep01-v3-common.py',encoding='utf-8').read())
import shutil
Z=Path(r'C:\live2d-test\ep01-v3-zoom-windows');T=Path(r'C:\live2d-test\ep01-v3-retiming')
PROTECTED=['8f05f74a-9828-40b2-bb72-86200cfbad3e','b101b7db-96d2-49b0-8885-4ff8f38e7a82']
async def main():
 async with m.client() as s:
  u=read(T/'states.json')['front'];inv=read(Z/'source-inventory.json');D={o['name']:o['guid'] for o in inv['objects']}
  assert not (Z/'state.json').exists(),'Do not apply twice'
  await m.call(s,'save_as_new',dict(document_uid=u,path=str(Z/'secchan_zoom_step01_copy.cmo3')))
  before={g:digest(await raw(s,'object',dict(document_uid=u,object_guid=g))) for g in PROTECTED}
  put(Z/'protected-before.json',before)
  hidden=[o for o in inv['objects'] if 'chair' in o['name'].lower() or 'yeswood' in o['name'].lower()]
  edits=[dict(operation='set_visibility',arguments=dict(object_guid=o['guid'],visible=False)) for o in hidden]
  obj=read(Z/'source-objects'/(D['Ep01_elbow_circle']+'.json'));neutral=next(f for f in obj['forms'] if all(v==0 for v in kv(f).values()));p0=np.array(neutral['positions']);factor=3.0
  for f in obj['forms']:
   edits.append(dict(operation='set_form_positions',arguments=dict(object_guid=D['Ep01_elbow_circle'],form_guid=f['guid'],positions=(p0+factor*(np.array(f['positions'])-p0)).tolist())))
  plan=await m.call(s,'edit_batch',dict(document_uid=u,mode='plan',edits=edits));await m.call(s,'edit_batch',dict(document_uid=u,mode='apply',plan_id=plan['plan_id'],edits=edits))
  after={g:digest(await raw(s,'object',dict(document_uid=u,object_guid=g))) for g in PROTECTED};assert before==after
  await m.call(s,'save_as_new',dict(document_uid=u,path=str(Z/'secchan_zoom_step02_circle3.cmo3')))
  put(Z/'state.json',dict(uid=u,shoulder_displacement_factor=factor,hidden_chair_objects=[o['name'] for o in hidden],protected_after=after))
  poses=[]
  for scene,start,period in [('02_neck',8,5),('03_shoulders',8,4),('04_wrists_grip',6,4)]:
   src=read(T/'motions'/(scene+'-poses.json'))
   for q in range(8):
    f=round((start+q*period/8)*30);p=src[f]['parameters'].copy()
    if scene=='04_wrists_grip':
     for side in 'RL':
      p['ExWristRoll'+side]=round(p.get('ExWristRoll'+side,0)*20/18,6);p['ExWristPitch'+side]=round(p.get('ExWristPitch'+side,0)*4/3,6)
    poses.append(dict(name=scene+'_'+str(q),parameters=p))
  put(Z/'probe-poses.json',poses)
  await render(s,u,Z/'probe-render',poses,size=2048);await m.call(s,'release_renderers',dict(document_uid=u))
  contact=Image.new('RGB',(460*4,460*6),'#F7F3E9')
  for i,p in enumerate(poses):
   im=composite(Image.open(Z/'probe-render'/(p['name']+'.png')),'#F7F3E9');im.save(Z/'probe-render'/(p['name']+'-cream.png'));contact.paste(im.resize((460,460)),((i%4)*460,(i//4)*460))
  contact.save(Z/'probe-full-contact.png');print('PREPARED',read(Z/'state.json'),flush=True)
asyncio.run(main())
