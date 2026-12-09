exec(open('tmp/ep01-v3-common.py',encoding='utf-8').read())
T=Path(r'C:\live2d-test\ep01-v3-retiming')
async def main():
 while not (T/'render-index.json').exists():await asyncio.sleep(1)
 states=read(T/'states.json');index={s['name']:s for s in read(T/'motions/index.json')};held=read(T/'hold-events.json');out=[]
 async with m.client() as s:
  for kind,uid in states.items():
   top=read(E/'audit'/f'{kind}-mesh-topology.json');gs=[g for g,o in top.items() if o['visible'] and ('hand' in o['name'].lower() or 'foot' in o['name'].lower() or (kind!='front' and o['name'] in ['leg_r','static_body']))];events=[e for e in held if e['model']==kind];unique={};sets=[]
   for e in events:
    seg=index[e['segment']];poses=read(T/'motions'/seg['poses']);names=[]
    for f in range(e['first_frame'],e['last_frame']+1):
     p=poses[f]['parameters'];name='h_'+digest(p)[:20];unique[name]=dict(name=name,parameters=p);names.append(name)
    sets.append((e,names))
   evaluated={};ps=list(unique.values())
   for i in range(0,len(ps),16):
    r=await raw(s,'evaluate',dict(document_uid=uid,object_guids=gs,poses=ps[i:i+16],base_pose='default'))
    for p in r['poses']:evaluated[p['name']]={o['guid']:o for o in p['objects']}
   for e,names in sets:
    parts=[]
    for g in gs:
     objs=[evaluated[n][g] for n in names]
     if max(o['opacity'] for o in objs)<=.01:continue
     a=np.array([o['canvas_positions'] for o in objs]).reshape(len(objs),-1,2);delta=np.linalg.norm(np.ptp(a,axis=0),axis=1);scale=(1019 if kind=='front' else 888)/1792;parts.append(dict(name=top[g]['name'],maximum_bounding_diagonal_1080p=float(delta.max(initial=0)*scale),opacity_minimum=min(o['opacity'] for o in objs),opacity_maximum=max(o['opacity'] for o in objs)))
    row=dict(e,frames_sampled=len(names),parts=parts,maximum_hand_foot_delta_1080p=max(p['maximum_bounding_diagonal_1080p'] for p in parts));out.append(row)
   print('HOLD GEOMETRY',kind,len(events),len(ps),flush=True)
 put(T/'hold-geometry-audit.json',dict(method='Every frame of all26 holds, visible hand/foot ArtMeshes; per-vertex XY bounding-box diagonal bounds any pairwise displacement, actual1080p placement',holds=len(out),maximum_delta_1080p=max(r['maximum_hand_foot_delta_1080p'] for r in out),all_within_1px=all(r['maximum_hand_foot_delta_1080p']<=1 for r in out),rows=out));print('HOLD RESULT',{k:v for k,v in read(T/'hold-geometry-audit.json').items() if k!='rows'},flush=True)
asyncio.run(main())
