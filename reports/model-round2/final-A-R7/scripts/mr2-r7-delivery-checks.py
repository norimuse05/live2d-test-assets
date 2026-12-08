exec(open('tmp/mr2-common.py',encoding='utf-8').read())
T=O/'final-instructions/R7-work'
async def main():
 u=read(T/'state.json')['front'];folder=T/'material-check';folder.mkdir(exist_ok=True);rows=[]
 async with m.client() as s:
  for o in read(O/'snapshots/before-chair/front/index.json')['objects']:
   if 'texture_rgba_sha256' not in o:continue
   p=folder/(o['guid']+'.png')
   if not p.exists():await m.call(s,'export_mesh_texture',dict(document_uid=u,object_guid=o['guid'],path=str(p)))
   actual=hashlib.sha256(Image.open(p).convert('RGBA').tobytes()).hexdigest();rows.append(dict(name=o['name'],guid=o['guid'],expected=o['texture_rgba_sha256'],actual=actual,identical=actual==o['texture_rgba_sha256']))
  put(T/'material-preservation.json',dict(all_identical=all(r['identical'] for r in rows),count=len(rows),method='Original ArtMesh RGBA source textures, not atlas layout',rows=rows));assert all(r['identical'] for r in rows)
  sdkuid=(await m.call(s,'open_project',dict(path=read(T/'model.json')['path'],wait_seconds=20)))['document_uid']
  # Open of the same path may select the existing document. Save as separate copy
  # before changing atlas metadata; object/keyform definitions stay identical.
  sdkpath=T/'sdk-source/secchan_round2_R7_sdk.cmo3';sdkpath.parent.mkdir(exist_ok=True)
  await m.call(s,'save_as_new',dict(document_uid=sdkuid,path=str(sdkpath)))
  inv=await raw(s,'objects',dict(document_uid=sdkuid));before={o['guid']:digest(await raw(s,'object',dict(document_uid=sdkuid,object_guid=o['guid']))) for o in inv['objects']}
  atlas=await raw(s,'edit_texture_atlas',dict(document_uid=sdkuid,action='inspect'));page=await raw(s,'edit_texture_atlas',dict(document_uid=sdkuid,action='create_page',name='R7_Chair_1to1',width=2048,height=2048));put(T/'sdk-page.json',page);atlas2=await raw(s,'edit_texture_atlas',dict(document_uid=sdkuid,action='inspect'));pg=next(p['guid'] for p in atlas2['pages'] if p['name']=='R7_Chair_1to1');placements=[]
  for i,mat in enumerate(atlas['unplaced_materials']):placements.append(dict(material_guid=mat['guid'],page_guid=pg,x=8+(i//3)*600,y=[8,569,985][i%3],rotation=0))
  await m.call(s,'edit_texture_atlas',dict(document_uid=sdkuid,action='place',placements=placements));after={o['guid']:digest(await raw(s,'object',dict(document_uid=sdkuid,object_guid=o['guid']))) for o in inv['objects']};assert before==after
  await m.call(s,'save_as_new',dict(document_uid=sdkuid,path=str(sdkpath)));put(T/'sdk-atlas-only-guard.json',dict(original_editor_model=read(T/'model.json'),sdk_source_path=str(sdkpath),sdk_source_sha256=sha(sdkpath),object_definitions_identical=before==after,objects_checked=len(before),placements=placements))
  out=T/'sdk-native-r2';result=await m.job(s,await m.call(s,'export_runtime_model',dict(document_uid=sdkuid,directory=str(out),name='secchan_round2_R7',execution='job',request_id='R7_final_fc8cf7a7_export02')));put(T/'sdk-export-result.json',result)
  print('MATERIALS IDENTICAL',len(rows),'SDK EXPORTED',flush=True)
 old=read(REPO/'reports/ep01-production-render/source-proof.json')['motion_hashes'];motion=[]
 for r in read(E/'motions/index.json'):
  actual={k:sha(E/'motions'/r[k]) for k in ['can3','motion3']};motion.append(dict(name=r['name'],hashes=actual,identical=actual==old[r['name']]))
 put(T/'old-motion-preservation.json',dict(count=len(motion),all_identical=all(r['identical'] for r in motion),rows=motion));assert all(r['identical'] for r in motion)
asyncio.run(main())
