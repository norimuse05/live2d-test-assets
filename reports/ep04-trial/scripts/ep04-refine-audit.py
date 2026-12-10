exec(open('tmp/ep04-common.py',encoding='utf-8').read())
async def main():
 geom=json.loads(gzip.decompress((B/'stretch-geometry.json.gz').read_bytes()));D={o['name']:o for o in read(B/'inventory.json')['objects']};gs={n:D[n]['guid'] for n in ['upperarm_r','Ep01_polish_upperarm_r']};out=[]
 def area(x,tri):q=x[tri];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return (a[:,0]*b[:,1]-a[:,1]*b[:,0])/2
 async with m.client() as s:
  for n,g in gs.items():
   obj=await raw(s,'object',dict(document_uid=U,object_guid=g));put(B/'objects'/(n+'.json'),obj);tri=np.array(obj['indices']).reshape(-1,3);ref=next(o for o in geom[0]['objects'] if o['guid']==g);a0=area(np.array(ref['canvas_positions']).reshape(-1,2),tri);bad=[]
   for f,row in enumerate(geom):
    o=next(o for o in row['objects'] if o['guid']==g)
    if o['opacity']<.99:continue
    ar=area(np.array(o['canvas_positions']).reshape(-1,2),tri);ids=np.flatnonzero((ar*a0<0)&(abs(a0)>5e-7))
    for j in ids:bad.append(dict(frame=f,triangle=int(j),reference_area_native_px2=float(a0[j]),current_area_native_px2=float(ar[j]),current_area_1080p_px2=float(ar[j]*(1019/1792)**2)))
   out.append(dict(name=n,rows=bad,largest_absolute_current_area_1080p_px2=max([abs(r['current_area_1080p_px2']) for r in bad] or [0]),reference_opacity=ref['opacity']))
 put(B/'stretch-inversion-detail.json',out);print('INVERSION DETAIL',[(x['name'],len(x['rows']),x['largest_absolute_current_area_1080p_px2'],x['reference_opacity']) for x in out],flush=True)
asyncio.run(main())
