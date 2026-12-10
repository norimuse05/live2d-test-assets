exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
def area(x,tr):
 q=x[tr];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return (a[:,0]*b[:,1]-a[:,1]*b[:,0])*(1019/1792)**2/2
async def main():
 base=read(STEP3/'poses.json');planned=[]
 for row in base:
  p=dict(row['parameters']);a=p['ExArmRaiseR']/30;p['ExShoulderShrug']=round(.4*a*a*(3-2*a),3);planned.append(dict(name=row['name'],parameters=p))
 audit=[];land=[];index={};mapping=[];unique={};inv=read(B/'inventory.json')['objects'];vis=[o for o in inv if o['type']=='CArtMeshSource' and o.get('visible') and o.get('visible_in_hierarchy')];objs={};caps=read(STEP3/'cap-preservation.json');shape_scope=[]
 async with m.client() as s:
  for i,o in enumerate(vis):
   obj=await raw(s,'object',dict(document_uid=U,object_guid=o['guid'],geometry=True,form_guids=[]));objs[o['guid']]=dict(name=o['name'],indices=np.array(obj['indices']).reshape(-1,3));shape_scope.append(dict(guid=o['guid'],name=o['name'],triangles=len(obj['indices'])//3))
   if i%20==0:print('MESH',i,len(vis),flush=True)
  anim=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep04_step4_shoulder40',fps=30,duration_frames=271));aid=anim['document_uid'];track=anim['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL'}
  edits=[dict(track_guid=track,parameter_id=k,keys=[dict(frame=i,value=r['parameters'][k],interpolation='step' if k in step else 'linear') for i,r in enumerate(planned)]) for k in planned[0]['parameters']];await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=edits));maxerr=0
  for k in planned[0]['parameters']:
   got=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id=k,frames=list(range(271))))
   for r in got['samples']:
    f=r['frame'];maxerr=max(maxerr,abs(r['value']-planned[f]['parameters'][k]));planned[f]['parameters'][k]=r['value']
  (B/'motions').mkdir(exist_ok=True);await m.call(s,'save_as_new',dict(document_uid=aid,path=str(B/'motions/shoulder40.can3')));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=str(B/'motions/shoulder40.motion3.json')));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(B/'poses.json',planned)
  for i in range(0,271,10):
   actual=planned[i:i+10];refs=[dict(name=r['name'],parameters=base[i+j]['parameters']) for j,r in enumerate(actual)]
   ev0=await raw(s,'evaluate',dict(document_uid=U,object_guids=list(objs),poses=refs,base_pose='default'));ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=list(objs),poses=actual,base_pose='default'))
   for ref,row in zip(ev0['poses'],ev['poses']):
    old={o['guid']:o for o in ref['objects']};cur={o['guid']:o for o in row['objects']};out=[]
    for g,o in cur.items():
     if o['opacity']<.001:continue
     x=np.array(o['canvas_positions']).reshape(-1,2);y=np.array(old[g]['canvas_positions']).reshape(-1,2);ar=area(x,objs[g]['indices']);br=area(y,objs[g]['indices']);sign=(abs(br)>.001)&(ar*br<=0);out.append(dict(name=objs[g]['name'],opacity=o['opacity'],max_displacement_1080p=float(np.linalg.norm(x-y,axis=1).max()*1019/1792),new_material_flip_candidates=int(sign.sum()),max_flip_area_1080p=float(abs(ar[sign]).max()) if sign.any() else 0))
    gaps={}
    for cap in caps:
     x=np.array(cur[cap['guid']]['canvas_positions']).reshape(-1,2);y=np.array(cur[cap['source_guid']]['canvas_positions']).reshape(-1,2);gaps[cap['side']]=float(np.linalg.norm(x-y[cap['cap_vertex_to_source']],axis=1).max()*1019/1792)
    audit.append(dict(frame=int(row['name'][1:]),cap_match_error_1080p=gaps,visible_meshes=out))
   put(B/'shape-audit-progress.json',audit);print('AUDIT',min(i+10,271),271,flush=True)
  scope=[]
  for p in (B/'before').glob('*.json'):
   old=read(p);new=await raw(s,'object',dict(document_uid=U,object_guid=old['guid']));same=new==old;assert same,p.stem;scope.append(dict(name=p.stem,definition_unchanged=same))
  for cap in caps:
   texture=B/'textures'/('cap-'+cap['side']+'.png');texture.parent.mkdir(exist_ok=True);await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=cap['guid'],path=str(texture)));same=Image.open(texture).convert('RGBA').tobytes()==Image.open(STEP2/'textures'/(cap['source_name']+'.png')).convert('RGBA').tobytes();assert same
  for p in planned:
   name='p_'+digest(p['parameters'])[:24];unique[name]=dict(name=name,parameters=p['parameters']);mapping.append(name)
  for i in range(0,len(unique),40):
   ps=list(unique.values())[i:i+40];dest=B/'renders'/f'b{i:04d}';await render(s,U,dest,ps,1024);await m.call(s,'release_renderers',dict(document_uid=U))
   for p in ps:index[p['name']]=str(dest/(p['name']+'.png'))
   print('RENDER',min(i+40,len(unique)),len(unique),flush=True)
 put(B/'shape-audit.json',audit);put(B/'shape-scope.json',shape_scope);put(B/'scope-guard.json',scope);put(B/'render-index.json',index);put(B/'frame-map.json',dict(stretch=mapping))
 put(B/'cycle-verification.json',dict(frames=270,endpoint_samples=271,unique_poses=len(unique),native_timeline_readback_max_error=maxerr,only_shoulder_parameter_changed=all({k:v for k,v in a['parameters'].items() if k!='ExShoulderShrug'}=={k:v for k,v in b['parameters'].items() if k!='ExShoulderShrug'} for a,b in zip(base,planned)),shoulder_max=max(r['parameters']['ExShoulderShrug'] for r in planned),new_material_flip_candidates=sum(o['new_material_flip_candidates'] for f in audit for o in f['visible_meshes']),max_cap_match_error_1080p=max(v for f in audit for v in f['cap_match_error_1080p'].values()),R7_unchanged=sha(SOURCE)=='fc8cf7a7aa0013223e75d28d54d205deb2a395fcf6c15bbeb2232311178fd3ce',source3_sha256=sha(SOURCE3),source3_unchanged=sha(SOURCE3)==read(B/'document.json')['source_sha256']))
 print('CYCLE COMPLETE',read(B/'cycle-verification.json'),flush=True)
asyncio.run(main())
