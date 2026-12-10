exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
async def main():
 records=[];peak={o['guid']:o for o in read(B/'baseline-probe-geometry.json')['poses'][-1]['objects']}
 async with m.client() as s:
  for e in read(B/'candidate-A-order.json'):await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=read(B/'before'/(e['name']+'.json'))['guid'],form_guid=e['form'],properties={'draw_order':e['old']},compact=True))
  for side in ['r','l']:
   n='Ep01_polish_upperarm_'+side;o=read(B/'before'/(n+'.json'));world=np.array(peak[o['guid']]['canvas_positions']).reshape(-1,2);tri=np.array(o['indices']).reshape(-1,3);center=world[tri].mean(1);box=[698,490,751,550] if side=='r' else [1041,490,1103,550];keep=((center[:,0]>=box[0])&(center[:,0]<=box[2])&(center[:,1]>=box[1])&(center[:,1]<=box[3]));selected=tri[keep];vertices=np.unique(selected);ix={int(v):i for i,v in enumerate(vertices)};indices=[ix[int(v)] for v in selected.reshape(-1)];src=np.array(o['source_positions']).reshape(-1,2)[vertices];assert len(indices)>9
   ids={x['guid'] for x in (await raw(s,'objects',dict(document_uid=U)))['objects']};await m.call(s,'duplicate_objects',dict(document_uid=U,object_guids=[o['guid']]));g=next(x['guid'] for x in (await raw(s,'objects',dict(document_uid=U)))['objects'] if x['guid'] not in ids);await m.call(s,'rename_object',dict(document_uid=U,object_guid=g,name='EP04_existing_sleeve_cap_front_'+side))
   check=await m.call(s,'set_mesh_topology',dict(document_uid=U,object_guid=g,positions=src.reshape(-1).tolist(),indices=indices,preflight=True));put(B/f'cap-{side}-preflight.json',check)
   result=await m.call(s,'set_mesh_topology',dict(document_uid=U,object_guid=g,positions=src.reshape(-1).tolist(),indices=indices));put(B/f'cap-{side}-topology.json',result)
   cap=await raw(s,'object',dict(document_uid=U,object_guid=g));put(B/f'cap-{side}-after-topology.json',cap)
   for f in cap['forms']:
    v=kv(f);alpha=1 if v.get('ExArmRaise'+side.upper()) in [26,30] and v.get('ExArmFront'+side.upper(),0)==0 and v.get('ExExerciseActive',0)==0 else 0
    await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=g,form_guid=f['guid'],properties={'opacity':alpha,'draw_order':460},compact=True))
   records.append(dict(side=side,guid=g,source_guid=o['guid'],source_name=n,source_vertex_indices=vertices.tolist(),source_triangle_indices=np.nonzero(keep)[0].tolist(),triangles=len(selected),vertices=len(vertices),source_peak_box=box))
   print('CAP',side,g,len(vertices),len(selected),flush=True)
  put(B/'cap-rig.json',records);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(STEP2/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [0,15,22,23,24,25,26,28,30]]
  await render(s,U,B/'candidate-B',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-B'/(p['name']+'.png'))) for p in ps],B/'candidate-B-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step03_split_cap_candidate.cmo3')))
asyncio.run(main())
