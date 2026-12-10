exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
NS=['cardigan_front_l','Ep01_polish_cardigan_front_l','upperarm_l_inner_base']
def cross(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
async def main():
 obs={n:read(B/'before'/(n+'.json')) for n in NS};gs={o['guid']:n for n,o in obs.items()};oldraw=json.loads(gzip.decompress((FIRST/'stretch-geometry.json.gz').read_bytes()));old=[{gs[o['guid']]:np.array(o['canvas_positions']).reshape(-1,2) for o in r['objects'] if o['guid'] in gs} for r in oldraw];del oldraw
 currentraw=json.loads(gzip.decompress((B/'geometry.json.gz').read_bytes()));new=[{gs[o['guid']]:np.array(o['canvas_positions']).reshape(-1,2) for o in r['objects'] if o['guid'] in gs} for r in currentraw];del currentraw
 factors={}
 for n,o in obs.items():
  tr=np.array(o['indices']).reshape(-1,3);cs=[]
  for a,b in zip(old,new):
   x=a[n][tr];v=(b[n]-a[n])[tr];e1=x[:,1]-x[:,0];e2=x[:,2]-x[:,0];v1=v[:,1]-v[:,0];v2=v[:,2]-v[:,0];ar=cross(e1,e2);ok=abs(ar)>.0062;cs.append(np.c_[(cross(v1,e2)[ok]+cross(e1,v2)[ok])/ar[ok],cross(v1,v2)[ok]/ar[ok]])
  c=np.concatenate(cs);lo,hi=0,1
  for i in range(28):
   q=(lo+hi)/2
   if np.min(1+c[:,0]*q+c[:,1]*q*q)>=.25:lo=q
   else:hi=q
  factors[n]=lo*.9;print('WORLD LIMIT',n,factors[n],flush=True)
 oldfac={x['name']:x['applied_displacement_factor'] for x in read(B/'candidate-C4-safety.json')}
 async with m.client() as s:
  for n,o in obs.items():
   now=await raw(s,'object',dict(document_uid=U,object_guid=o['guid']))
   for a,b in zip(o['forms'],now['forms']):
    if a['positions']==b['positions']:continue
    x=np.array(a['positions']);y=np.array(b['positions']);z=x+(y-x)*(factors[n]/oldfac[n]);await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=o['guid'],form_guid=a['guid'],positions=z.tolist(),compact=True))
  put(B/'candidate-C5-world-safety.json',factors);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-C5',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-C5'/(p['name']+'.png'))) for p in ps],B/'candidate-C5-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step08_world_area_limited_trial.cmo3')))
asyncio.run(main())
