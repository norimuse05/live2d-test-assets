exec(open('tmp/ep01-v3-common.py',encoding='utf-8').read())
T=Path(r'C:\live2d-test\ep01-v3-retiming')
async def main():
 states=read(T/'states.json');index=read(T/'motions/index.json');unique={k:{} for k in states};mapping=[]
 for seg in index:
  for f,row in enumerate(read(T/'motions'/seg['poses'])):
   values=row['parameters'];name='p_'+digest(values)[:24];unique[seg['model']][name]=dict(name=name,parameters=values);mapping.append(dict(segment=seg['name'],model=seg['model'],local_frame=f,global_frame=round(seg['global_start']*30)+f,endpoint=f==seg['preview_frames'],pose=name))
 put(T/'all-frame-map.json',mapping);print('UNIQUE POSES', {k:len(v) for k,v in unique.items()},flush=True)
 async with m.client() as s:
  for kind,uid in states.items():
   rows=list(unique[kind].values());put(T/f'{kind}-unique-poses.json',rows);root=T/'renders'/kind;root.mkdir(parents=True,exist_ok=True)
   for i in range(0,len(rows),80):
    batch=rows[i:i+80];dest=root/f'batch_{i:04d}'
    if all((dest/(p['name']+'.png')).exists() for p in batch):continue
    if dest.exists():raise RuntimeError('Incomplete batch, preserve '+str(dest))
    await render(s,uid,dest,batch,size=1024);await m.call(s,'release_renderers',dict(document_uid=uid));print('NATIVE RENDERED',kind,min(i+80,len(rows)),len(rows),flush=True)
 print('ALL NATIVE RENDERS COMPLETE',flush=True)
asyncio.run(main())
