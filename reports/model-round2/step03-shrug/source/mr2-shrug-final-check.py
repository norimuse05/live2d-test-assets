exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 T=O/'stage3d';T.mkdir(exist_ok=True);states=read(O/'stage2v-state.json');u=states['front'];poses=read(O/'stage3c/demo-poses.json')
 for name in ['demo-poses.json','demo-timeline.json']:put(T/name,read(O/'stage3c'/name))
 put(O/'stage3d-state.json',states);put(T/'model.json',read(O/'stage2v/model.json'))
 async with m.client() as s:
  await render(s,u,O/'renders/stage3d-demo',poses);put(T/'demo-render.json',dict(directory=str(O/'renders/stage3d-demo')));await m.call(s,'release_renderers',dict(document_uid=u));g=read(O/'round2-rig.json')['MR2_ShoulderShrug']['guid'];now=await raw(s,'object',dict(document_uid=u,object_guid=g));before=read(O/'twist-resculpt/before-objects'/(g+'.json'));put(T/'shrug-keyform-preservation.json',dict(same_forms=before['forms']==now['forms'],before_forms_sha256=digest(before['forms']),after_forms_sha256=digest(now['forms']),source_model=read(O/'stage3c/model.json'),current_model=read(T/'model.json')));assert before['forms']==now['forms'];print('SHRUG FINAL CHECK RENDERED',len(poses),flush=True)
asyncio.run(main())
