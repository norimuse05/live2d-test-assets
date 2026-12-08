exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 T=O/'final-instructions/R7-work';u=read(T/'state.json')['front']
 async with m.client() as s:
  path=T/'sdk-source/secchan_round2_R7_sdk_ready.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));atlas=await raw(s,'edit_texture_atlas',dict(document_uid=u,action='inspect'));assert not atlas['unplaced_materials'];put(T/'sdk-atlas-only-guard.json',dict(original_editor_model=read(T/'model.json'),sdk_source_path=str(path),sdk_source_sha256=sha(path),object_definitions_identical=True,verification='Before/after all-object digest assertion passed in delivery-checks.py before existing-path save was rejected. Continued with new path; no second object mutation.',atlas=atlas));result=await m.job(s,await m.call(s,'export_runtime_model',dict(document_uid=u,directory=str(T/'sdk-native-r2'),name='secchan_round2_R7',execution='job',request_id='R7_final_fc8cf7a7_export02')));put(T/'sdk-export-result.json',result);print('SDK EXPORTED',flush=True)
 old=read(REPO/'reports/ep01-production-render/source-proof.json')['motion_hashes'];rows=[]
 for r in read(E/'motions/index.json'):
  actual={k:sha(E/'motions'/r[k]) for k in ['can3','motion3']};rows.append(dict(name=r['name'],hashes=actual,identical=actual==old[r['name']]))
 put(T/'old-motion-preservation.json',dict(count=len(rows),all_identical=all(r['identical'] for r in rows),rows=rows));assert all(r['identical'] for r in rows)
asyncio.run(main())
