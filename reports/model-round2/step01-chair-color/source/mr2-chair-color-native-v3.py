exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 states=read(O/'stage1-state.json');art=read(O/'chair-art-v3/manifest.json');out=O/'stage1r3';out.mkdir(exist_ok=True);progress=read(out/'progress.json') if (out/'progress.json').exists() else {}
 async with m.client() as s:
  for model,u in states.items():
   if model in progress:continue
   inv=await m.call(s,'objects',dict(document_uid=u));old=[o for o in inv['objects'] if 'chair' in o['name'].lower() or o['name'].startswith('yeswood_')]
   for o in old:await m.call(s,'set_visibility',dict(document_uid=u,object_guid=o['guid'],visible=False))
   new=[];part=(await m.call(s,'create_part',dict(document_uid=u,name='MR2_YESWOOD_shadow_v3')))['guid']
   for i,r in enumerate(art[model]['layers']):
    existing=next((o for o in inv['objects'] if o['name']==r['name']+'_shadow_v3'),None)
    if existing:d=existing;await m.call(s,'set_visibility',dict(document_uid=u,object_guid=d['guid'],visible=True))
    else:d=await m.call(s,'import_png',dict(document_uid=u,name=r['name']+'_shadow_v3',path=r['png'],affine=r['affine'],draw_order=90+i))
    await m.call(s,'move_to_part',dict(document_uid=u,object_guid=d['guid'],part_guid=part));new.append(dict(guid=d['guid'],**r))
   originals=read(O/'snapshots/before-chair'/model/'index.json')['inventory']['objects'];originals=[o for o in originals if 'chair' not in o['name'].lower()];after=await snapshot(s,u,model,'after-chair-shadow-v3',originals);before=read(O/'snapshots/before-chair'/model/'index.json')['objects'];assert digest(after)==digest(before)
   path=out/f'secchan_round2_step01_color_{model}.cmo3';saved=await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));assert saved['saved']
   if model=='front':
    poses=[dict(name='neutral',parameters={'ExExerciseActive':1,'ExHandsLap':1,'ExArmArtR':4,'ExArmArtL':4}),dict(name='arms_side',parameters={'ExArmRaiseR':18,'ExArmRaiseL':18}),dict(name='raise150',parameters={'ExArmRaiseR':30,'ExArmRaiseL':30}),dict(name='chair_hold_original',parameters={'ExHandCloseR':1,'ExHandCloseL':1}),dict(name='chair_hold_art',parameters={'ExExerciseActive':1,'ExArmArtR':0,'ExArmArtL':0,'ExHandCloseR':1,'ExHandCloseL':1}),dict(name='chair_hold_art_lap0',parameters={'ExExerciseActive':1,'ExHandsLap':0,'ExArmArtR':4,'ExArmArtL':4,'ExHandCloseR':1,'ExHandCloseL':1})]
   else:poses=[dict(name='knee_'+str(v),parameters={'ExKneeR':v}) for v in [0,15,30]]
   if model=='front':
    poses.extend(dict(name='chair_grip_lap_'+str(v).replace('.','_'),parameters={'ExExerciseActive':1,'ExHandsLap':v,'ExArmArtR':0,'ExArmArtL':0}) for v in [.2,.35,.5])
   await render(s,u,O/'renders'/('chair-shadow-v3-'+model),poses)
   # A separate, chair-only document gives an actual Native-rendered underlayer without toggling or editing any character part.
   size=art[model]['size'];chair=(await m.call(s,'create_blank_project',dict(width=size[0],height=size[1])))['document_uid']
   for i,r in enumerate(art[model]['layers']):await m.call(s,'import_png',dict(document_uid=chair,name=r['name'],path=r['png'],affine=r['affine'],draw_order=90+i))
   cpath=out/f'audit_chair_only_{model}.cmo3';await m.call(s,'save_as_new',dict(document_uid=chair,path=str(cpath)));await render(s,chair,O/'renders'/('chair-shadow-v3-underlay-'+model),[dict(name='chair_only',parameters={})]);await m.call(s,'close_saved',dict(document_uid=chair,wait_seconds=15));await m.call(s,'release_renderers',dict(document_uid=u))
   progress[model]=dict(uid=u,path=str(path),sha256=sha(path),new_chairs=new,character_objects=len(after),character_materials=sum('texture_rgba_sha256' in r for r in after),character_all_exact=True,poses=poses);put(out/'progress.json',progress);print('COLOR MODEL READY',model,flush=True)
 put(O/'stage1r3-state.json',states)
asyncio.run(main())
