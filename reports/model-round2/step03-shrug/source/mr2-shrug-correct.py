exec(open('tmp/mr2-rig-correct.py',encoding='utf-8').read().split('async def main():')[0])
async def main():
 T=O/'stage3c';T.mkdir(exist_ok=True);states=read(O/'stage2c-state.json');u=states['front'];rig=read(O/'round2-rig.json');g=rig['MR2_ShoulderShrug']['guid'];canvas=np.array(rig['MR2_ShoulderShrug']['canvas'])
 async with m.client() as s:
  before=await raw(s,'object',dict(document_uid=u,object_guid=g));zero=next(f for f in before['forms'] if kv(f)['ExShoulderShrug']==0)
  change=await setwarp(s,u,g,canvas,shrug_correct,'ExShoulderShrug');after=await raw(s,'object',dict(document_uid=u,object_guid=g));zero_after=next(f for f in after['forms'] if kv(f)['ExShoulderShrug']==0);assert digest(zero)==digest(zero_after)
  rig['MR2_ShoulderShrug'].update(**change,status='active, arm-region translation up to 16 canvas pixels; neck/chest blend, face region excluded');put(O/'round2-rig.json',rig)
  path=T/'secchan_round2_step03_final_front.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));put(T/'model.json',dict(path=str(path),sha256=sha(path),stage='3c'));put(O/'stage3c-state.json',states);put(T/'neutral-guard.json',dict(unchanged_zero_form_sha256=digest(zero),zero_form_exact=True,only_modified_keys=[.5,1],other_objects_or_parameters_modified=False,base_model=read(O/'stage2c/model.json')))
  for name in ['demo-poses.json','demo-timeline.json']:put(T/name,read(O/'stage3'/name))
  root=O/'renders/stage3c-demo';await render(s,u,root,read(T/'demo-poses.json'));put(T/'demo-render.json',dict(directory=str(root)));await m.call(s,'release_renderers',dict(document_uid=u));print('CORRECT SHRUG SAVED AND RENDERED',flush=True)
asyncio.run(main())
