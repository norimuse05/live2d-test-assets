exec(open('tmp/mr2-r7-build.py',encoding='utf-8').read().split('\nasync def main():')[0])
def area(p,tr):v=p[tr];a=v[:,1]-v[:,0];b=v[:,2]-v[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
async def main():
 u=read(T/'state.json')['front'];top=read(E/'audit/front-mesh-topology.json');poses=read(T/'demo-poses.json');I=read(T/'input-inventory.json');D={o['name']:o['guid'] for o in I['objects']};measure=[D[n] for n in ['shirt','face','neck','EP01_selected_r_neutral_fore','EP01_selected_l_neutral_fore','EP01_flat_hand_r_neutral','EP01_flat_hand_l_neutral','EP01_selected_r_neutral_upper','EP01_selected_l_neutral_upper']];records=[];summaries=[]
 async with m.client() as s:
  zero=await raw(s,'evaluate',dict(document_uid=u,object_guids=list(top),poses=[dict(name='zero',parameters=BASE)],base_pose='default'));neutral={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in zero['poses'][0]['objects']};active=[o['guid'] for o in zero['poses'][0]['objects'] if o['opacity']>.01 and top[o['guid']]['visible']];tr={g:np.array(top[g]['indices']).reshape(-1,3) for g in active};refs={g:area(neutral[g],tr[g]) for g in active}
  for start in range(0,len(poses),12):
   data=await raw(s,'evaluate',dict(document_uid=u,object_guids=active,poses=poses[start:start+12],base_pose='default'))
   for p in data['poses']:
    issues=[];minimum=1e10;fixed=0
    for o in p['objects']:
     g=o['guid'];pos=np.array(o['canvas_positions']).reshape(-1,2);ref=refs[g];valid=abs(ref)>.05;r=area(pos,tr[g])[valid]/ref[valid];minimum=min(minimum,float(r.min(initial=1e10)));bad=np.flatnonzero(valid)[np.flatnonzero(r<-.0001)];deg=int(np.count_nonzero(abs(area(pos,tr[g])[valid])<1e-4))
     if len(bad) or deg:issues.append(dict(guid=g,name=top[g]['name'],inverted_triangles=bad.tolist(),degenerate=deg))
     if any(word in top[g]['name'] for word in ['chair','pelvis','thigh','shin','foot']):fixed=max(fixed,float(abs(pos-neutral[g]).max()))
    records.append(dict(name=p['name'],minimum_area_ratio=minimum,issues=issues,fixed_lower_max_delta=fixed))
   print('R7 GEOMETRY',min(start+12,len(poses)),len(poses),flush=True)
  for q in [-1,-.5,0,.5,1]:
   for face in [False,True]:
    ps=dict(BASE,ExTorsoTwist=q,ParamAngleX=q*30 if face else 0,ExTwistFaceDetail=q if face else 0,ParamEyeBallX=.4*q if face else 0);data=await raw(s,'evaluate',dict(document_uid=u,object_guids=measure,poses=[dict(name='key',parameters=ps)],base_pose='default'));row=dict(q=q,face=face,parts={})
    for o in data['poses'][0]['objects']:dxdy=np.median(np.array(o['canvas_positions']).reshape(-1,2)-neutral[o['guid']],axis=0);row['parts'][top[o['guid']]['name']]=dict(dx_1080p=float(dxdy[0]*SCALE),dy_1080p=float(dxdy[1]*SCALE))
    summaries.append(row)
  shrink=read(T/'shrug-before.json');current=await raw(s,'object',dict(document_uid=u,object_guid=read(O/'round2-rig.json')['MR2_ShoulderShrug']['guid']));assert digest(shrink)==digest(current);put(T/'shrug-preservation.json',dict(identical=True,sha256=digest(current)))
 put(T/'demo-geometry.json',dict(poses=len(records),active_meshes=len(active),inverted=sum(len(i['inverted_triangles']) for r in records for i in r['issues']),degenerate=sum(i['degenerate'] for r in records for i in r['issues']),fixed_lower_max_delta=max(r['fixed_lower_max_delta'] for r in records),minimum_area_ratio=min(r['minimum_area_ratio'] for r in records),rows=records));put(T/'part-measurements.json',summaries);print('R7 GEOMETRY RESULT',{k:v for k,v in read(T/'demo-geometry.json').items() if k!='rows'},flush=True)
asyncio.run(main())
