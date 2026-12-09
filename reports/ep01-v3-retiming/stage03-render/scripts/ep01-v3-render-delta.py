exec(open('tmp/ep01-v3-common.py',encoding='utf-8').read())
T=Path(r'C:\live2d-test\ep01-v3-retiming')
async def main():
 old=read(T/'left-unique-poses.json');last=T/'renders/left'/f'batch_{(len(old)-1)//80*80:04d}'/(old[-1]['name']+'.png');start=time.time();printed=0
 while not last.exists():
  if time.time()-start>3600:raise RuntimeError('Initial Native render not complete')
  if time.time()-printed>30:print('WAITING INITIAL NATIVE RENDER',flush=True);printed=time.time()
  await asyncio.sleep(1)
 await asyncio.sleep(2);index=read(T/'motions/index.json');states=read(T/'states.json');u={k:{} for k in states};mapping=[]
 for seg in index:
  for f,p in enumerate(read(T/'motions'/seg['poses'])):
   name='p_'+digest(p['parameters'])[:24];u[seg['model']][name]=dict(name=name,parameters=p['parameters']);mapping.append(dict(segment=seg['name'],model=seg['model'],local_frame=f,global_frame=seg['global_start']*30+f,endpoint=f==seg['preview_frames'],pose=name))
 cache={kind:{p.stem:p for root in [T/'renders'/kind,T/'renders-delta'/kind,T/'renders-delta-r3'/kind] if root.exists() for p in root.rglob('p_*.png')} for kind in states}
 async with m.client() as s:
  for kind,rows in u.items():
   ps=list(rows.values());put(T/f'{kind}-unique-poses.json',ps);missing=[p for p in ps if p['name'] not in cache[kind]];print('FINAL DELTA',kind,len(missing),flush=True)
   for i in range(0,len(missing),60):
    batch=missing[i:i+60];dest=T/'renders-delta-r3'/kind/f'batch_{i:04d}';await render(s,states[kind],dest,batch,size=1024);await m.call(s,'release_renderers',dict(document_uid=states[kind]));cache[kind].update({p['name']:dest/(p['name']+'.png') for p in batch});print('DELTA RENDERED',kind,i+len(batch),flush=True)
 put(T/'all-frame-map.json',mapping);put(T/'render-index.json',{kind+'/'+n:str(cache[kind][n]) for kind,rows in u.items() for n in rows});print('FINAL RENDER INDEX READY',flush=True)
asyncio.run(main())
