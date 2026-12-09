exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
def embed(obj,points):
 src=np.array(obj['source_positions']).reshape(-1,2);tr=np.array(obj['indices']).reshape(-1,3);p=np.array(points);W=np.zeros((len(p),len(src)));done=np.zeros(len(p),bool)
 for tri in tr:
  a=src[tri];mat=np.vstack([a.T,np.ones(3)])
  if abs(np.linalg.det(mat))<1e-8:continue
  sel=np.flatnonzero(~done&np.all(p>=a.min(0)-.01,axis=1)&np.all(p<=a.max(0)+.01,axis=1))
  if not len(sel):continue
  w=np.linalg.solve(mat,np.c_[p[sel],np.ones(len(sel))].T).T;ok=w.min(1)>-.0001;ids=sel[ok];W[ids[:,None],tri]=w[ok];done[ids]=True
 return W[done]
async def main():
 u=read(B/'state.json')['uid'];inv=read(B/'inventory.json');hands=[o for o in inv['objects'] if o['type']=='CArtMeshSource' and (o['name'] in ['hand_r','hand_l'] or o['name'].startswith('EP01_flat_hand_')) and o['visible'] and o['visible_in_hierarchy']];D={o['guid']:o for o in hands};weights={};out=[];refs=[]
 async with m.client() as s:
  # Find the actual visible hand materials in both rig states before measuring them.
  sample=read(B/'motions-r2/01_breath-poses.json');ev=await raw(s,'evaluate',dict(document_uid=u,object_guids=list(D),poses=[dict(name='lap',parameters=sample[621]['parameters']),dict(name='top',parameters=sample[741]['parameters'])],base_pose='default'));active={o['guid'] for p in ev['poses'] for o in p['objects'] if o['opacity']>.01};print('VISIBLE HAND MATERIALS',[D[g]['name'] for g in active],flush=True)
  for g in active:
   obj=await raw(s,'object',dict(document_uid=u,object_guid=g));path=B/'hand-materials-r2'/(g+'.png');path.parent.mkdir(exist_ok=True);meta=await m.call(s,'export_mesh_texture',dict(document_uid=u,object_guid=g,path=str(path)));arr=np.array(Image.open(path).convert('RGBA'));y,x=np.where(arr[:,:,3]>200);points=np.c_[x,y][::8];a=meta['image_to_source'];source=np.c_[points[:,0]*a[0]+points[:,1]*a[1]+a[2],points[:,0]*a[3]+points[:,1]*a[4]+a[5]];W=embed(obj,source);assert len(W)>20;weights[g]=W.mean(0);refs.append(dict(guid=g,name=D[g]['name'],texture_sha256=sha(path),sampled_opaque_points=len(W)))
  for seg in read(B/'plan.json')['segments']:
   scene=seg['scene'];ps=read(B/'motions-r2'/(scene+'-poses.json'));frames=set()
   for e in seg['events']:frames.update([round(e['inhale_local']*30),round(e['exhale_local']*30),round(e['end_local']*30)])
   if scene=='01_breath':frames.update(range(621,862))
   positions={};frame_rows=[]
   for k in range(0,len(fs:=sorted(frames)),24):
    result=await raw(s,'evaluate',dict(document_uid=u,object_guids=list(active),poses=[dict(name=str(f),parameters=ps[f]['parameters']) for f in fs[k:k+24]],base_pose='default'))
    for p in result['poses']:
     hand={};f=int(p['name'])
     for o in p['objects']:
      if o['opacity']<.99:continue
      n=D[o['guid']]['name'];side='R' if n=='hand_r' or '_r_' in n else 'L';xy=weights[o['guid']]@np.array(o['canvas_positions']).reshape(-1,2);hand[side]=dict(material=n,point_1080p=(xy*1019/1792+[450,30]).tolist())
     assert set(hand)=={'R','L'},(scene,f,hand);positions[f]=hand;frame_rows.append(dict(frame=f,hands=hand))
   for e in seg['events']:
    a=positions[round(e['inhale_local']*30)];b=positions[round(e['exhale_local']*30)];c=positions[round(e['end_local']*30)];measure={side:dict(movement_1080p=float(np.linalg.norm(np.array(b[side]['point_1080p'])-a[side]['point_1080p'])),rest=a[side],peak=b[side],return_to_rest_1080p=float(np.linalg.norm(np.array(c[side]['point_1080p'])-a[side]['point_1080p']))) for side in 'RL'};assert min(v['movement_1080p'] for v in measure.values())>=150;out.append(dict(scene=scene,**e,hands=measure))
   put(B/(scene+'-hand-track.json'),frame_rows)
  put(B/'hand-movement-audit.json',dict(method='Actual opaque material centroid embedded barycentrically in Native evaluated mesh; final1080p affine 1019/1792 + (450,30)',measurements=out,materials=refs,minimum_movement_1080p=min(h['movement_1080p'] for r in out for h in r['hands'].values())))
 print('HAND MOVEMENT',read(B/'hand-movement-audit.json')['minimum_movement_1080p'],flush=True)
asyncio.run(main())
