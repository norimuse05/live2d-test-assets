exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
from scipy import ndimage
def embed(obj,points):
 src=np.array(obj['source_positions']).reshape(-1,2);tr=np.array(obj['indices']).reshape(-1,3);p=np.array(points);W=np.zeros((len(p),len(src)));done=np.zeros(len(p),bool)
 for tri in tr:
  a=src[tri];mat=np.vstack([a.T,np.ones(3)])
  if abs(np.linalg.det(mat))<1e-8:continue
  sel=np.flatnonzero(~done&np.all(p>=a.min(0)-.01,axis=1)&np.all(p<=a.max(0)+.01,axis=1))
  if not len(sel):continue
  w=np.linalg.solve(mat,np.c_[p[sel],np.ones(len(sel))].T).T;keep=w.min(1)>-.0001;ids=sel[keep];W[ids[:,None],tri]=w[keep];done[ids]=True
 return W[done]
async def main():
 u=read(Z/'state.json')['uid'];inv=read(Z/'source-inventory.json');D={o['name']:o['guid'] for o in inv['objects']};idx={r['name']:r for r in read(T/'motions/index.json')};allposes={};maps={}
 for scene in globals().get('ACTIVE_SCENES',SCENES):
  rows=list(scene_poses(scene));put(Z/(scene+'-poses.json'),rows);maps[scene]=[p['name'] for p in rows[:-1]]
  for p in rows:allposes[p['name']]=dict(name=p['name'],parameters=p['parameters'])
 put(Z/'frame-map.json',maps);print('UNIQUE ZOOM POSES',len(allposes),flush=True)
 async with m.client() as s:
  if not (Z/'tracks.json').exists():
   weights={};objs={};names=['hair_front','EP01_selected_r_shoulder_fore','EP01_selected_l_shoulder_fore','EP01_flat_hand_r_front','EP01_flat_hand_l_front']
   for n in names:
    g=D[n];obj=read(Z/'source-objects'/(g+'.json'));objs[n]=obj;path=Z/'landmarks'/(n+'.png');path.parent.mkdir(exist_ok=True)
    if path.exists():meta=read(path.with_suffix('.json'))
    else:meta=await m.call(s,'export_mesh_texture',dict(document_uid=u,object_guid=g,path=str(path)));put(path.with_suffix('.json'),meta)
    a=np.array(Image.open(path).convert('RGBA'))[:,:,3]>200;edge=a&~ndimage.binary_erosion(a);yy,xx=np.where(edge);pts=np.c_[xx,yy][::3];aff=meta['image_to_source']
    # General affine is [a,b,tx,c,d,ty], matching Native's export metadata.
    source=np.c_[pts[:,0]*aff[0]+pts[:,1]*aff[1]+aff[2],pts[:,0]*aff[3]+pts[:,1]*aff[4]+aff[5]]
    W=embed(obj,source);assert len(W)>10,(n,meta)
    scene=SCENES[0] if n=='hair_front' else SCENES[1] if 'shoulder' in n else SCENES[2];start=8 if scene!=SCENES[2] else 6;p=list(scene_poses(scene))[start*30]
    r=await raw(s,'evaluate',dict(document_uid=u,object_guids=[g],parameters=p['parameters'],base_pose='default'));ob=r['objects'][0] if 'objects' in r else r['poses'][0]['objects'][0];xy=W@np.array(ob['canvas_positions']).reshape(-1,2)
    if n=='hair_front':sel=xy[:,1]<=xy[:,1].min()+3
    elif 'shoulder' in n:sel=xy[:,1]>=np.quantile(xy[:,1],.96)
    else:
     # Track the distal opaque outline, where the hand motion is easiest to see.
     cx=np.median(xy[:,0]);sel=xy[:,0]<np.quantile(xy[:,0],.15) if '_r_' in n else xy[:,0]>np.quantile(xy[:,0],.85)
    weights[n]=W[sel].mean(0);print('LANDMARK',n,xy[sel].mean(0).tolist(),flush=True)
   tracks={};geo=[];top=read(E/'audit/front-mesh-topology.json');gs=[g for g,v in top.items() if v['visible'] and not any(x in v['name'].lower() for x in ['chair','yeswood'])];base={}
   for scene in globals().get('ACTIVE_SCENES',SCENES):
    ns=['hair_front'] if scene==SCENES[0] else names[1:3] if scene==SCENES[1] else names[3:5];rows=list(scene_poses(scene));start=8 if scene!=SCENES[2] else 6;period=5 if scene==SCENES[0] else 4
    # Exact first-cycle trajectory plus 10-frame sampling over preparation, both directions and return.
    frames=sorted(set(range(0,len(rows),10))|set(range(start*30,(start+period)*30+1)));records=[]
    for k in range(0,len(frames),24):
     fs=frames[k:k+24];ps=[dict(name=str(f),parameters=rows[f]['parameters']) for f in fs];r=await raw(s,'evaluate',dict(document_uid=u,object_guids=[D[n] for n in ns],poses=ps,base_pose='default'))
     for p in r['poses']:
      data={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in p['objects']};records.append(dict(frame=int(p['name']),points={n:(weights[n]@data[D[n]]*2048/1792).tolist() for n in ns}))
    tracks[scene]=records
    # Check actual visible geometry at a dense complete turn, with a baseline in the same exercise pose.
    ps=[dict(name=str(f),parameters=rows[f]['parameters']) for f in range(start*30,(start+period)*30+1,5)]
    for k in range(0,len(ps),4):
     r=await raw(s,'evaluate',dict(document_uid=u,object_guids=gs,poses=ps[k:k+4],base_pose='default'))
     for p in r['poses']:
      parts=[]
      for ob in p['objects']:
       g=ob['guid'];xy=np.array(ob['canvas_positions']).reshape(-1,2);tr=np.array(top[g]['indices']).reshape(-1,3);v=xy[tr];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];ar=a[:,0]*b[:,1]-a[:,1]*b[:,0]
       if g not in base or p['name']==str(start*30):base[g]=ar
       if ob['opacity']<.01:continue
       valid=abs(base[g])>.05;ratio=ar[valid]/base[g][valid]
       parts.append(dict(name=top[g]['name'],flipped_triangles=int((ratio<0).sum()),minimum_area_ratio=float(ratio.min(initial=1))))
      geo.append(dict(scene=scene,frame=int(p['name']),parts=parts))
    print('TRACKED',scene,len(records),flush=True)
   put(Z/'tracks.json',tracks);put(Z/'geometry-audit.json',geo)
  rows=list(allposes.values());index={}
  for i in range(0,len(rows),40):
   batch=rows[i:i+40];dest=Z/'renders'/f'batch_{i:04d}'
   if not all((dest/(p['name']+'.png')).exists() for p in batch):
    assert not dest.exists(),'Incomplete batch must be preserved: '+str(dest)
    await render(s,u,dest,batch,size=2048);await m.call(s,'release_renderers',dict(document_uid=u))
   for p in batch:index[p['name']]=str(dest/(p['name']+'.png'))
   put(Z/'render-index-progress.json',index);print('RENDERED',min(i+40,len(rows)),len(rows),flush=True)
  put(Z/'render-index.json',index)
 print('NATIVE ZOOM COMPLETE',flush=True)
asyncio.run(main())
