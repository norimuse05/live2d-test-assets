exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 states=read(O/'stage0-state.json');art=read(O/'chair-art/manifest.json');progress=O/'stage1-progress.json';done=read(progress) if progress.exists() else {}
 async with m.client() as s:
  for model,u in states.items():
   if model in done:continue
   baseline=O/'snapshots/before-chair'/model/'index.json'
   if baseline.exists():before=read(baseline)['objects']
   else:before=await snapshot(s,u,model,'before-chair')
   inv=await m.call(s,'objects',dict(document_uid=u));chairs=[o for o in inv['objects'] if 'chair' in o['name'].lower()];new=[]
   for o in chairs:await m.call(s,'set_visibility',dict(document_uid=u,object_guid=o['guid'],visible=False))
   part=await m.call(s,'create_part',dict(document_uid=u,name='MR2_YESWOOD_Y00S12_static'))
   for i,r in enumerate(art[model]['layers']):
    g=await m.call(s,'import_png',dict(document_uid=u,name=r['name'],path=r['png'],affine=r['affine'],draw_order=90+i));await m.call(s,'move_to_part',dict(document_uid=u,object_guid=g['guid'],part_guid=part['guid']));new.append(dict(**r,guid=g['guid']))
   originals=[o for o in inv['objects'] if 'chair' not in o['name'].lower()]
   after=await snapshot(s,u,model,'after-chair',originals);assert before==after,(model,'character dependency or pixels changed')
   out=O/'stage1'/f'secchan_round2_step01_{model}.cmo3';out.parent.mkdir(exist_ok=True)
   saved=await m.call(s,'save_as_new',dict(document_uid=u,path=str(out)));assert saved['saved']
   poses=[dict(name='neutral',parameters={'ExExerciseActive':1,'ExHandsLap':1,'ExArmArtR':4,'ExArmArtL':4})] if model=='front' else [dict(name='knee_'+str(v),parameters={'ExKneeR':v}) for v in [0,15,30]]
   if model=='front':
    idx=read(E/'motions/index.json')
    for seg in idx:
     if seg['model']!='front':continue
     ps=read(E/'motions'/seg['poses']);worst=read(E/'audit/temporal-change-candidates.json')[seg['name']][0]['frame'];poses.append(dict(name=seg['name']+'_worst',parameters=ps[worst]['parameters']))
    poses.extend([dict(name='march_r',parameters={'ExExerciseActive':1,'ExHandsLap':1,'ExMarchR':1,'ExArmArtR':4,'ExArmArtL':4}),dict(name='march_l',parameters={'ExExerciseActive':1,'ExHandsLap':1,'ExMarchL':1,'ExArmArtR':4,'ExArmArtL':4})])
   await render(s,u,O/'renders'/('chair-v1-'+model),poses)
   done[model]=dict(uid=u,model_path=str(out),sha256=sha(out),old_chairs=chairs,new_chairs=new,character_objects_compared=len(after),character_textures_compared=sum('texture_rgba_sha256' in r for r in after),character_all_exact=True,poses=poses);put(progress,done);print('STAGE1',model,'SAVED AND CHARACTER EXACT',flush=True)
 put(O/'stage1-state.json',states)
asyncio.run(main())
