exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
async def main():
 old=read(B/'cap-rig.json');put(B/'cap-rig-wide.json',old);out=[];peak={o['guid']:o for o in read(B/'baseline-probe-geometry.json')['poses'][-1]['objects']}
 async with m.client() as s:
  for r in old:
   o=read(B/'before'/(r['source_name']+'.json'));tri=np.array(o['indices']).reshape(-1,3);xy=np.array(peak[o['guid']]['canvas_positions']).reshape(-1,2);c=xy[tri].mean(1);center=np.array([726,524] if r['side']=='r' else [1076,519]);radii=np.array([22,19] if r['side']=='r' else [21,24]);sel=np.sum(((c-center)/radii)**2,axis=1)<=1;selected=tri[sel];vs=np.unique(selected);mp={int(v):i for i,v in enumerate(vs)};src=np.array(o['source_positions']).reshape(-1,2)[vs];indices=[mp[int(v)] for v in selected.reshape(-1)]
   await m.call(s,'set_mesh_topology',dict(document_uid=U,object_guid=r['guid'],positions=src.reshape(-1).tolist(),indices=indices));out.append(dict(r,source_vertex_indices=vs.tolist(),source_triangle_indices=np.nonzero(sel)[0].tolist(),triangles=len(selected),vertices=len(vs),ellipse_center=center.tolist(),ellipse_radii=radii.tolist()));print('TIGHT',r['side'],len(vs),len(selected),flush=True)
  put(B/'cap-rig.json',out);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(STEP2/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [24,26,28,30]]
  await render(s,U,B/'candidate-C',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-C'/(p['name']+'.png'))) for p in ps],B/'candidate-C-contact.png',2)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step04_tighter_cap_candidate.cmo3')))
asyncio.run(main())
