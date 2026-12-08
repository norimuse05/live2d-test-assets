exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 stage=sys.argv[1];baseline_stage=sys.argv[2] if len(sys.argv)>2 else '1r3b';states=read(O/f'stage{stage}-state.json');result={};stageRoot=O/f'stage{stage}'
 async with m.client() as s:
  for model,u in states.items():
   old=read(E/'audit'/f'{model}-unique-poses.json');poses=[dict(name=p['name'],parameters=p['parameters']) for p in old]
   root=O/'renders'/f'stage{stage}-ep01-{model}';root.mkdir(exist_ok=True)
   for start in range(0,len(poses),128):
    chunk=poses[start:start+128];dest=root/f'batch_{start:04d}'
    if all((dest/(p['name']+'.png')).is_file() for p in chunk):continue
    if dest.exists():raise RuntimeError('Incomplete native directory; preserve and choose fresh render root '+str(dest))
    await render(s,u,dest,chunk,size=896);await m.call(s,'release_renderers',dict(document_uid=u));print('REGRESSION RENDER',stage,model,start+len(chunk),'/',len(poses),flush=True)
   rows=[];maximum=0;changed=0
   lookup={r['name']:r['image'] for r in read(O/f'stage{baseline_stage}'/f'{model}-unique-poses.json')} if int(stage[0])>=2 else {}
   for p in old:
    f=next(root.glob('batch_*/'+p['name']+'.png'));row=dict(name=p['name'],parameters=p['parameters'],image=str(f),sha256=sha(f))
    if int(stage[0])>=2:
     a=np.array(Image.open(f).convert('RGBA'),dtype=np.int16);b=np.array(Image.open(lookup[p['name']]).convert('RGBA'),dtype=np.int16);valid=(a[:,:,3]>0)|(b[:,:,3]>0);delta=np.max(abs(a-b),axis=2);row.update(difference_pixels=int(np.count_nonzero(delta[valid])),maximum_channel_difference=int(delta[valid].max(initial=0)));maximum=max(maximum,row['maximum_channel_difference']);changed+=row['difference_pixels']
    rows.append(row)
   put(stageRoot/f'{model}-unique-poses.json',rows);result[model]=dict(unique_poses=len(rows),maximum_channel_difference=maximum,difference_pixels_sum=changed,all_frame_samples=read(E/'audit/all-frame-summary.json')[model]['mapped_frame_samples'])
 put(stageRoot/'ep01-regression-summary.json',dict(stage=stage,baseline_stage=baseline_stage,models=result,method='All existing Native CAN3 float32 poses rerendered; 18000 timeline frames plus 13 endpoints mapped. New controls use zero defaults. Compared to the stated baseline_stage at the same resolution and pose.'));print('REGRESSION COMPLETE',json.dumps(result),flush=True)
asyncio.run(main())
