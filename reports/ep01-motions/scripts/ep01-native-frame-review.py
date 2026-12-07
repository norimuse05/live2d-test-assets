"""Render/evaluate every distinct Native CAN3 pose and map all 18,000 frames to it."""
import sys,json,asyncio,hashlib,struct
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'ep01-results';A=O/'audit';A.mkdir(exist_ok=True)
def area(p,idx):
 a,b,c=p[idx[:,0]],p[idx[:,1]],p[idx[:,2]];d=b-a;e=c-a;return d[:,0]*e[:,1]-d[:,1]*e[:,0]
async def evaluate_without_duplicate_raw_log(s,args):
 r=await s.call_tool('cubism_native_evaluate',args)
 if r.isError:raise RuntimeError(str(r.content))
 return r.structuredContent if r.structuredContent is not None else json.loads(r.content[0].text)
async def main():
 index=json.loads((O/'motions/index.json').read_text());states={k:json.loads(p.read_text())['uid'] for k,p in [('front',O/'state.json'),('right',O/'side/right-state.json'),('left',O/'side/left-state.json')]};mapping=[];summaries={}
 async with m.client() as s:
  for model,U in states.items():
   inv=await m.call(s,'objects',dict(document_uid=U));defaults={p['id']:p.get('default',p.get('default_value',0)) for p in inv['parameters']};unique={};frames=[]
   for seg in index:
    if seg['model']!=model:continue
    for f,pose in enumerate(json.loads((O/'motions'/seg['poses']).read_text())):
     values={**defaults,**pose['parameters']};ordered=sorted(values);blob=b''.join(struct.pack('<f',values[k]) for k in ordered);sha=hashlib.sha256(blob).hexdigest();name='pose_'+sha[:20]
     if sha not in unique:unique[sha]=dict(name=name,parameters={k:struct.unpack('<f',struct.pack('<f',values[k]))[0] for k in ordered})
     row=dict(segment=seg['name'],frame=f,global_frame=round(seg['global_start']*30)+f,endpoint=f==seg['preview_frames'],model=model,pose=name,sha256=sha);frames.append(row)
   mapping.extend(frames);poses=list(unique.values());(A/(model+'-unique-poses.json')).write_text(json.dumps(poses));geo={}
   for o in inv['objects']:
    if o['type']!='CArtMeshSource':continue
    g=o['guid'];d=await m.call(s,'object',dict(document_uid=U,object_guid=g,geometry=True,form_guids=[]));geo[g]={k:d[k] for k in ['name','indices','source_positions']};geo[g]['visible']=d.get('visible',True) and d.get('visible_in_hierarchy',True)
   (A/(model+'-mesh-topology.json')).write_text(json.dumps(geo));tri={g:np.array(o['indices']).reshape(-1,3) for g,o in geo.items()};refs={g:area(np.array(o['source_positions']).reshape(-1,2),tri[g]) for g,o in geo.items()};orientation=-1 if model=='left' else 1
   proof=json.loads((A/(model+'-geometry-equivalence.json')).read_text());assert proof['cmo3_sha256']==hashlib.sha256((O/('secchan_ep01_'+model+'.cmo3')).read_bytes()).hexdigest();canonical={group['canonical']:group['members'] for group in proof['groups']}
   rows=[]
   for start in range(0,len(poses),40):
    if (A/'pause-frame-review.flag').exists():
     print('PAUSED AT SAFE BATCH BOUNDARY',model,start,flush=True);return
    chunk=poses[start:start+40];cache=A/(model+'-geometry40-'+proof['cmo3_sha256'][:12]+'-'+str(start).zfill(5)+'.json')
    if cache.exists():rows.extend(json.loads(cache.read_text()));continue
    active_one=all(p['parameters'].get('ExExerciseActive')==1 for p in chunk);selected=[g for g in canonical if not (active_one and proof['objects'][g]['hidden_at_exercise_active_1'])];data=await evaluate_without_duplicate_raw_log(s,dict(document_uid=U,object_guids=selected,poses=chunk,base_pose='default'));batch=[]
    for pose in data['poses']:
     issues=[];minratio=1e30;bounds=[1e30,1e30,-1e30,-1e30]
     for o in pose['objects']:
      g=o['guid']
      if o['opacity']<=.01 or not geo[g]['visible']:continue
      p=np.array(o['canvas_positions']).reshape(-1,2);ref=refs[g];valid=np.abs(ref)>.05;cur=area(p,tri[g]);ratio=orientation*cur[valid]/ref[valid]
      if len(ratio):minratio=min(minratio,float(ratio.min()))
      invs=int((ratio<-.0001).sum());deg=int((np.abs(cur[valid])<1e-4).sum())
      if invs or deg:issues.append(dict(mesh=geo[g]['name'],inverted=invs,degenerate=deg,identical_geometry_aliases=[geo[a]['name'] for a in canonical[g] if a!=g]))
      bounds=[min(bounds[0],float(p[:,0].min())),min(bounds[1],float(p[:,1].min())),max(bounds[2],float(p[:,0].max())),max(bounds[3],float(p[:,1].max()))]
     batch.append(dict(pose=pose['name'],minimum_area_ratio=minratio,issues=issues,visible_vertex_bounds=bounds,evaluated_geometry_groups=len(selected),equivalence_proof=model+'-geometry-equivalence.json'))
    cache.write_text(json.dumps(batch));rows.extend(batch);print('GEOMETRY',model,start+len(chunk),'/',len(poses),flush=True)
   assert len(rows)==len(poses) and {r['pose'] for r in rows}=={p['name'] for p in poses}
   # Reuse only existing poses of this unchanged model revision; larger jobs reduce renderer snapshots.
   root=O/'renders/all-frames'/model/proof['cmo3_sha256'][:12];existing={p.stem:p for p in root.rglob('pose_*.png')} if root.exists() else {};missing=[p for p in poses if p['name'] not in existing]
   for start in range(0,len(missing),2048):
    chunk=missing[start:start+2048];directory=root/('batch_'+chunk[0]['name'])
    if directory.exists():raise RuntimeError('Incomplete render directory; preserve it and choose a fresh revision: '+str(directory))
    directory.parent.mkdir(parents=True,exist_ok=True)
    await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=str(directory),poses=chunk,base_pose='default',width=1024,height=1024,request_id='ep01-'+model+'-'+proof['cmo3_sha256'][:12]+'-'+chunk[0]['name'])))
    existing.update({p['name']:directory/(p['name']+'.png') for p in chunk})
    print('RENDER',model,start+len(chunk),'/',len(poses),flush=True)
   report=dict(model=model,distinct_poses=len(poses),mapped_frame_samples=len(frames),expected_global_orientation=orientation,inverted_triangles=sum(i['inverted'] for r in rows for i in r['issues']),degenerate_triangles=sum(i['degenerate'] for r in rows for i in r['issues']),rows=rows)
   (A/(model+'-all-frame-geometry.json')).write_text(json.dumps(report));summaries[model]={k:v for k,v in report.items() if k!='rows'}
   for p in poses:assert existing[p['name']].is_file();p['image']=str(existing[p['name']])
   (A/(model+'-unique-poses.json')).write_text(json.dumps(poses))
  (A/'all-frame-map.json').write_text(json.dumps(mapping));(A/'all-frame-summary.json').write_text(json.dumps(summaries,indent=2));print('ALL FRAME',summaries,flush=True)
asyncio.run(main())
