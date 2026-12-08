exec(open('tmp/mr2-common.py',encoding='utf-8').read())
T=O/'final-instructions/R7-work'
async def main():
 u=read(T/'state.json')['front'];top=read(E/'audit/front-mesh-topology.json');worst=min(read(T/'demo-geometry.json')['rows'],key=lambda r:r['minimum_area_ratio']);pose=next(p for p in read(T/'demo-poses.json') if p['name']==worst['name'])
 async with m.client() as s:
  ev=await raw(s,'evaluate',dict(document_uid=u,object_guids=list(top),poses=[dict(name='zero',parameters=dict(ExExerciseActive=1,ExHandsLap=0,ExArmArtR=0,ExArmArtL=0)),pose],base_pose='default'));zero={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in ev['poses'][0]['objects']};mins=[]
  for o in ev['poses'][1]['objects']:
   if o['opacity']<.01 or not top[o['guid']]['visible']:continue
   g=o['guid'];tr=np.array(top[g]['indices']).reshape(-1,3)
   def area(p):
    v=p[tr];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
   ref=area(zero[g]);valid=abs(ref)>.05;r=area(np.array(o['canvas_positions']).reshape(-1,2))[valid]/ref[valid];i=int(np.argmin(r));mins.append(dict(name=top[g]['name'],minimum_ratio=float(r[i]),triangle=int(np.flatnonzero(valid)[i]),neutral_double_area_native=float(ref[valid][i])))
  put(T/'worst-local-area-final.json',dict(pose=pose,objects=sorted(mins,key=lambda r:r['minimum_ratio'])));print('WORST LOCAL AREA',sorted(mins,key=lambda r:r['minimum_ratio'])[:3],flush=True)
  inv=read(T/'input-inventory.json');D={o['name']:o['guid'] for o in inv['objects']};gs=[o['guid'] for o in inv['objects'] if o['type']=='CArtMeshSource'];rs=sorted(read(O/'stage2za/front-unique-poses.json'),key=lambda r:r['difference_pixels'],reverse=True)[:3];ps=[dict(name=r['name'],parameters=r['parameters']) for r in rs]
  a=await raw(s,'evaluate',dict(document_uid=u,object_guids=gs,poses=ps,base_pose='default'));v=(await m.call(s,'open_project',dict(path=read(T/'source.json')['path'],wait_seconds=20)))['document_uid'];b=await raw(s,'evaluate',dict(document_uid=v,object_guids=gs,poses=ps,base_pose='default'));await m.call(s,'close_saved',dict(document_uid=v,wait_seconds=20));out=[]
  for p,r in zip(a['poses'],b['poses']):
   old={o['guid']:o for o in r['objects']};d=[(np.max(abs(np.array(o['canvas_positions'])-np.array(old[o['guid']]['canvas_positions']))),o['guid']) for o in p['objects'] if o['opacity']>.01];out.append(dict(pose=p['name'],max_active_geometry_delta_native=float(max(d)[0]),max_part=next(n for n,g in D.items() if g==max(d)[1])))
  put(T/'regression-current-worst-geometry.json',out);print('CURRENT WORST GEOMETRY',out,flush=True)
asyncio.run(main())
