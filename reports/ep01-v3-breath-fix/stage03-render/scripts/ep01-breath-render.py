exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
async def main():
 u=read(B/'state.json')['uid'];index={};unique={};mapping={}
 for seg in read(B/'plan.json')['segments']:
  rows=read(B/'motions-r2'/(seg['scene']+'-poses.json'));mapping[seg['scene']]=[]
  for p in rows[:-1]:
   name='p_'+digest(p['parameters'])[:24];unique[name]=dict(name=name,parameters=p['parameters']);mapping[seg['scene']].append(name)
 # Reuse only this task's already-rendered poses with exactly the same parameter dictionary.
 probe=read(B/'motions-r2/01_breath-poses.json')
 for p in (B/'cycle-probe-r2').glob('f*.png'):
  f=int(p.stem[1:]);index['p_'+digest(probe[f]['parameters'])[:24]]=str(p)
 put(B/'frame-map.json',mapping);pending=[p for n,p in unique.items() if n not in index];put(B/'unique-poses.json',list(unique.values()));print('BREATH RENDER POSES',len(unique),'pending',len(pending),flush=True)
 async with m.client() as s:
  for i in range(0,len(pending),60):
   batch=pending[i:i+60];dest=B/'renders-r2'/f'batch_{i:04d}'
   if not all((dest/(p['name']+'.png')).exists() for p in batch):
    assert not dest.exists(),'Preserve incomplete render batch '+str(dest);await render(s,u,dest,batch,size=1024);await m.call(s,'release_renderers',dict(document_uid=u))
   for p in batch:index[p['name']]=str(dest/(p['name']+'.png'))
   put(B/'render-index-progress.json',index);print('BREATH NATIVE RENDER',min(i+60,len(pending)),len(pending),flush=True)
  put(B/'render-index.json',index)
 print('BREATH NATIVE RENDER COMPLETE',flush=True)
asyncio.run(main())
