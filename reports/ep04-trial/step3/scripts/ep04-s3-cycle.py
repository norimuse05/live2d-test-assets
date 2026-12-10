exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
def area(x,tr):
 q=x[tr];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return (a[:,0]*b[:,1]-a[:,1]*b[:,0])*(1019/1792)**2/2
async def main():
 poses=read(STEP2/'final/poses.json');put(B/'poses.json',poses);caps=read(B/'cap-rig.json');schema=[];audit=[];unique={};mapping=[];index={};baseline_read={};unchanged=[]
 async with m.client() as s:
  for p in (B/'before').glob('*.json'):
   old=read(p);now=await raw(s,'object',dict(document_uid=U,object_guid=old['guid']));assert now==old,old['name'];unchanged.append(old['name'])
  for r in caps:
   src=read(B/'before'/(r['source_name']+'.json'));cap=await raw(s,'object',dict(document_uid=U,object_guid=r['guid']));put(B/f'cap-{r["side"]}-final.json',cap);a=np.array(src['source_positions']).reshape(-1,2);b=np.array(cap['source_positions']).reshape(-1,2);dist=np.linalg.norm(b[:,None,:]-a[None,:,:],axis=2);mp=dist.argmin(1);err=float(dist.min(1).max());assert err<.002,err;ct=np.array(cap['indices']).reshape(-1,3);source_tri=mp[ct];allowed={tuple(sorted(t)) for t in np.array(src['indices']).reshape(-1,3)};assert all(tuple(sorted(t)) in allowed for t in source_tri)
   tex=B/'textures'/(r['source_name']+'.png');tex.parent.mkdir(exist_ok=True);await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=r['guid'],path=str(tex)));same=Image.open(tex).convert('RGBA').tobytes()==Image.open(STEP2/'textures'/(r['source_name']+'.png')).convert('RGBA').tobytes();assert same
   schema.append(dict(**r,cap_vertex_to_source=mp.tolist(),max_source_coordinate_error=err,texture_rgba_unchanged=same,shared_material_unchanged=cap.get('material_guid')==src.get('material_guid'),cap_indices=ct.tolist(),source_triangles=source_tri.tolist()));baseline_read[r['guid']]=(mp,ct,source_tri)
  gs=[g for r in caps for g in [r['guid'],r['source_guid']]]
  for i in range(0,len(poses),18):
   ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=gs,poses=poses[i:i+18],base_pose='default'))
   for row in ev['poses']:
    obs={o['guid']:o for o in row['objects']};out=[]
    for r in caps:
     ca=obs[r['guid']];so=obs[r['source_guid']];mp,ct,st=baseline_read[r['guid']];x=np.array(ca['canvas_positions']).reshape(-1,2);y=np.array(so['canvas_positions']).reshape(-1,2);err=float(np.linalg.norm(x-y[mp],axis=1).max()*1019/1792);ar=area(x,ct);br=area(y,st);bad=(abs(br)>.001)&(ar*br<=0);out.append(dict(side=r['side'],opacity=ca['opacity'],draw_order=ca['draw_order'],source_draw_order=so['draw_order'],max_match_error_1080p=err,new_material_flip_candidates=int(bad.sum()),max_flip_area_1080p=float(abs(ar[bad]).max()) if bad.any() else 0))
    audit.append(dict(frame=int(row['name'][1:]),caps=out))
   print('AUDIT',min(i+18,len(poses)),len(poses),flush=True)
  for p in poses:
   name='p_'+digest(p['parameters'])[:24];unique[name]=dict(name=name,parameters=p['parameters']);mapping.append(name)
  for i in range(0,len(unique),40):
   ps=list(unique.values())[i:i+40];dest=B/'renders'/f'b{i:04d}';await render(s,U,dest,ps,1024);await m.call(s,'release_renderers',dict(document_uid=U))
   for p in ps:index[p['name']]=str(dest/(p['name']+'.png'))
   print('RENDER',min(i+40,len(unique)),len(unique),flush=True)
 put(B/'shape-audit.json',audit);put(B/'cap-preservation.json',schema);put(B/'frame-map.json',dict(stretch=mapping));put(B/'render-index.json',index)
 put(B/'preservation.json',dict(source_step2_sha256=sha(STEP2/'secchan_step08_world_area_limited_trial.cmo3'),delivered_step2_sha256=sha(REPO/'reports/ep04-trial/step2/models/secchan_ep04_step2_trial_only.cmo3'),R7_sha256=sha(SOURCE),R7_unchanged=sha(SOURCE)=='fc8cf7a7aa0013223e75d28d54d205deb2a395fcf6c15bbeb2232311178fd3ce',original_objects_exactly_unchanged=unchanged,poses_identical_to_step2=True,frames=270,endpoint_samples=271,unique_poses=len(unique),added_meshes=2,added_parameters=0,new_material_flip_candidates=sum(o['new_material_flip_candidates'] for f in audit for o in f['caps']),max_cap_to_original_error_1080p=max(o['max_match_error_1080p'] for f in audit for o in f['caps'])))
 print('CYCLE COMPLETE',read(B/'preservation.json'),flush=True)
asyncio.run(main())
