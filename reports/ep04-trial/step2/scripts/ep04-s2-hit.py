exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 names=[p+'_'+side for side in ['r','l'] for p in ['upperarm','Ep01_polish_upperarm','cardigan_shoulder_patch','Ep01_polish_cardigan_shoulder_patch','axilla_wedge','Ep01_polish_axilla_wedge','cardigan_front','Ep01_polish_cardigan_front','forearm']]+['cardigan_back'];ev=json.loads(gzip.decompress((FIRST/'stretch-geometry.json.gz').read_bytes()))[120]['objects'];world={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in ev};out=[];D={o['name']:o for o in read(FIRST/'inventory.json')['objects']}
 async with m.client() as s:
  for n in names:
   op=B/'before'/(n+'.json')
   if not op.exists():put(op,await raw(s,'object',dict(document_uid=U,object_guid=D[n]['guid'])))
   o=read(op);path=B/'textures'/(n+'.png');path.parent.mkdir(exist_ok=True)
   if path.exists():meta=read(path.with_suffix('.json'))
   else:meta=await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=o['guid'],path=str(path)));put(path.with_suffix('.json'),meta)
   im=np.array(Image.open(path).convert('RGBA'));a=meta['image_to_source'];M=np.array([[a[0],a[1]],[a[3],a[4]]]);origin=np.array([a[2],a[5]]);xy=world[o['guid']];src=np.array(o['source_positions']).reshape(-1,2);tri=np.array(o['indices']).reshape(-1,3)
   for point in [[410.5,295.5],[407.5,299.5],[406.5,300.5],[609.5,295.5],[607.5,298.5],[612.5,300.5]]:
    p=np.array(point)*1.75
    for j,tr in enumerate(tri):
     t=xy[tr]
     if np.any(p<t.min(0)) or np.any(p>t.max(0)):continue
     mat=np.vstack([t.T,np.ones(3)])
     if abs(np.linalg.det(mat))<1e-6:continue
     bary=np.linalg.solve(mat,np.r_[p,1])
     if bary.min()<-.001:continue
     sp=bary@src[tr];ip=np.linalg.solve(M,sp-origin);ix,iy=np.rint(ip).astype(int)
     if 0<=iy<im.shape[0] and 0<=ix<im.shape[1]:out.append(dict(name=n,point=point,triangle=j,indices=tr.tolist(),source=sp.tolist(),pixel=[int(ix),int(iy)],rgba=im[iy,ix].tolist()))
  put(B/'pixel-hit-extra-diagnosis.json',out)
  print(json.dumps([r for r in out if r['rgba'][3]>80 and max(r['rgba'][:3])<140],ensure_ascii=False),flush=True)
asyncio.run(main())
