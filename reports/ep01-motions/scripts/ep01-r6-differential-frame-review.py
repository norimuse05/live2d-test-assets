"""Audit changed hand meshes at every pose; reuse only numerically proven unchanged dependencies."""
import sys,json,asyncio,hashlib
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'ep01-results';A=O/'audit'
def area(p,t):
 a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]];d=b-a;e=c-a;return d[:,0]*e[:,1]-d[:,1]*e[:,0]
async def main():
 U=json.loads((O/'state.json').read_text())['uid'];proof=json.loads((A/'r5-r6-dependency-proof.json').read_text());sha=hashlib.sha256((O/'secchan_ep01_front.cmo3').read_bytes()).hexdigest();assert sha==proof['after_cmo3_sha256'];poses=json.loads((O/'revisions/r5/audit/front-unique-poses.json').read_text());old=json.loads((O/'revisions/r5/audit/front-all-frame-geometry.json').read_text());assert old['inverted_triangles']==old['degenerate_triangles']==0;guids=[r['guid'] for r in proof['affected_art_meshes']];rows=[]
 async with m.client() as s:
  geo={g:await m.call(s,'object',dict(document_uid=U,object_guid=g,geometry=True,form_guids=[])) for g in guids};tri={g:np.array(o['indices']).reshape(-1,3) for g,o in geo.items()};ref={g:area(np.array(o['source_positions']).reshape(-1,2),tri[g]) for g,o in geo.items()}
  for start in range(0,len(poses),128):
   chunk=[dict(name=p['name'],parameters=p['parameters']) for p in poses[start:start+128]];raw=await s.call_tool('cubism_native_evaluate',dict(document_uid=U,object_guids=guids,poses=chunk,base_pose='default'))
   if raw.isError:raise RuntimeError(str(raw.content))
   data=raw.structuredContent if raw.structuredContent is not None else json.loads(raw.content[0].text)
   for pose in data['poses']:
    issues=[];minimum=1e30
    for ob in pose['objects']:
     if ob['opacity']<=.01:continue
     g=ob['guid'];p=np.array(ob['canvas_positions']).reshape(-1,2);cur=area(p,tri[g]);valid=np.abs(ref[g])>.05;ratio=cur[valid]/ref[g][valid];minimum=min(minimum,float(ratio.min()));ni=int((ratio<-.0001).sum());nd=int((np.abs(cur[valid])<1e-4).sum())
     if ni or nd:issues.append(dict(mesh=geo[g]['name'],inverted=ni,degenerate=nd))
    rows.append(dict(pose=pose['name'],issues=issues,minimum_affected_area_ratio=minimum,unchanged_meshes_proven_by='r5-r6-dependency-proof.json'))
   print('R6 HAND GEOMETRY',len(rows),'/',len(poses),flush=True)
  root=O/'renders/all-frames/front'/sha[:12]/'batch_all';await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=str(root),poses=[dict(name=p['name'],parameters=p['parameters']) for p in poses],base_pose='default',request_id='ep01-r6-all-front-'+sha[:12],width=1024,height=1024)))
  for p in poses:p['image']=str(root/(p['name']+'.png'));assert (root/(p['name']+'.png')).is_file()
  report=dict(model='front',cmo3_sha256=sha,distinct_poses=len(poses),mapped_frame_samples=old['mapped_frame_samples'],expected_global_orientation=1,inverted_triangles=sum(x['inverted'] for r in rows for x in r['issues']),degenerate_triangles=sum(x['degenerate'] for r in rows for x in r['issues']),method='All poses re-rendered. All 10 changed hand meshes evaluated at every pose; R5 results for 85 other meshes reused only after full native object/ancestor/parameter equality proof.',dependency_proof='r5-r6-dependency-proof.json',base_full_geometry_audit='revisions/r5/audit/front-all-frame-geometry.json',rows=rows);(A/'front-all-frame-geometry.json').write_text(json.dumps(report));(A/'front-unique-poses.json').write_text(json.dumps(poses));summary=json.loads((A/'all-frame-summary.json').read_text());summary['front']={k:report[k] for k in ['model','distinct_poses','mapped_frame_samples','expected_global_orientation','inverted_triangles','degenerate_triangles','cmo3_sha256','method']};(A/'all-frame-summary.json').write_text(json.dumps(summary,indent=2));print('R6 ALL FRAME',summary['front'],flush=True)
asyncio.run(main())
