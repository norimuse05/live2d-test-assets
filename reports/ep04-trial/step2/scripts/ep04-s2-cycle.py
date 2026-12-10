exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 planned=read(FIRST/'motions/stretch-poses.json')
 for row in planned:row['parameters'].pop('ExTrialAnkleCircleR',None)
 put(B/'poses.json',planned);unique={};mapping=[]
 for p in planned:
  name='p_'+digest(p['parameters'])[:24];unique[name]=dict(name=name,parameters=p['parameters']);mapping.append(name)
 put(B/'frame-map.json',dict(stretch=mapping));put(B/'unique-poses.json',list(unique.values()))
 ns=sorted({e['name'] for e in read(B/'candidate-C-tuck.json')});obs={n:read(B/'before'/(n+'.json')) for n in ns};baseline=json.loads(gzip.decompress((FIRST/'stretch-geometry.json.gz').read_bytes()));records=[];changes=[];index={};audit=[];after={};actual_changed=[]
 def area(x,tr):
  q=x[tr];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
 async with m.client() as s:
  for n,o in obs.items():
   now=await raw(s,'object',dict(document_uid=U,object_guid=o['guid']));after[n]=now;assert now['indices']==o['indices'];assert now['source_positions']==o['source_positions'];changed=[];order=[]
   for f,before in zip(now['forms'],o['forms']):
    assert f['guid']==before['guid'];assert f['keys']==before['keys']
    if f['positions']!=before['positions']:changed.append(dict(form=f['guid'],keys=kv(f),max_local_delta=float(np.linalg.norm(np.array(f['positions']).reshape(-1,2)-np.array(before['positions']).reshape(-1,2),axis=1).max())))
    if f.get('draw_order')!=before.get('draw_order'):order.append(f['guid'])
   assert not order,(n,order)
   if changed:actual_changed.append(n)
   tex=B/'textures'/(n+'.png');same=None
   if tex.exists():
    dest=B/'textures-after'/(n+'.png');dest.parent.mkdir(exist_ok=True);await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=o['guid'],path=str(dest)));same=Image.open(tex).convert('RGBA').tobytes()==Image.open(dest).convert('RGBA').tobytes();assert same,n
   changes.append(dict(name=n,changed_forms=changed,topology_unchanged=True,source_positions_unchanged=True,draw_order_unchanged=True,texture_rgba_unchanged=same))
  gs=[o['guid'] for o in obs.values()];names={o['guid']:n for n,o in obs.items()};scale=1019/1792
  for i in range(0,len(planned),12):
   ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=gs,poses=planned[i:i+12],base_pose='default'))
   for row in ev['poses']:
    f=int(row['name'][1:]);ref={o['guid']:o for o in baseline[f]['objects']};summary=[]
    for o in row['objects']:
     n=names[o['guid']];xy=np.array(o['canvas_positions']).reshape(-1,2);old=np.array(ref[o['guid']]['canvas_positions']).reshape(-1,2);tri=np.array(obs[n]['indices']).reshape(-1,3);a=area(xy,tri)*scale**2/2;b=area(old,tri)*scale**2/2
     material=(abs(b)>.001);new_bad=material&(a*b<=0);summary.append(dict(name=n,opacity=o['opacity'],max_displacement_1080p=float(np.linalg.norm(xy-old,axis=1).max()*scale),new_signed_area_flip_candidates=int(new_bad.sum()),tiny_or_preexisting_negative_candidates=int(((a*b<0)&~material).sum()),max_flip_triangle_area_1080p=float(abs(a[new_bad]).max()) if new_bad.any() else 0))
    audit.append(dict(frame=f,objects=summary));records.append(row)
   print('AUDIT',min(i+12,len(planned)),len(planned),flush=True)
  for i in range(0,len(unique),40):
   ps=list(unique.values())[i:i+40];dest=B/'renders'/f'b{i:04d}';await render(s,U,dest,ps,1024);await m.call(s,'release_renderers',dict(document_uid=U))
   for p in ps:index[p['name']]=str(dest/(p['name']+'.png'))
   put(B/'render-index-progress.json',index);print('RENDER',min(i+40,len(unique)),len(unique),flush=True)
 put(B/'render-index.json',index);put(B/'shape-audit.json',audit);put(B/'changes.json',changes);(B/'geometry.json.gz').write_bytes(gzip.compress(json.dumps(records,separators=(',',':')).encode()))
 put(B/'preservation.json',dict(source=str(SOURCE),source_sha256=sha(SOURCE),source_unchanged=sha(SOURCE)=='fc8cf7a7aa0013223e75d28d54d205deb2a395fcf6c15bbeb2232311178fd3ce',background_sha256=sha(BG),poses_identical_except_removed_unused_foot_parameter=all({k:v for k,v in a['parameters'].items() if k!='ExTrialAnkleCircleR'}==b['parameters'] for a,b in zip(read(FIRST/'motions/stretch-poses.json'),planned)),actual_changed_meshes=actual_changed,modified_forms=sum(len(x['changed_forms']) for x in changes),unique_poses=len(unique),frames=270,endpoint_samples=271,new_material_flip_candidates=sum(o['new_signed_area_flip_candidates'] for f in audit for o in f['objects'])))
 print('CYCLE COMPLETE',read(B/'preservation.json'),flush=True)
asyncio.run(main())
