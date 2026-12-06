import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];geo=json.loads((O/'geometry-validated.json').read_text());poses=json.loads((O/'audit-validated-parameters.json').read_text());tri={};areas={}
def area(p,idx):
 a,b,c=p[idx[:,0]],p[idx[:,1]],p[idx[:,2]];d=b-a;e=c-a;return d[:,0]*e[:,1]-d[:,1]*e[:,0]
for g,o in geo.items():
 tri[g]=np.array(o['indices']).reshape(-1,3);areas[g]=area(np.array(o['source_positions']).reshape(-1,2),tri[g])
async def main():
 rows=[]
 async with m.client() as s:
  for start in range(0,len(poses),10):
   out=await m.call(s,'evaluate',dict(document_uid=U,object_guids=list(geo),poses=poses[start:start+10],base_pose='default'))
   for pose in out['poses']:
    bad=[];minratio=1e9;bounds=[1e9,1e9,-1e9,-1e9]
    for o in pose['objects']:
     g=o['guid'];p=np.array(o['canvas_positions']).reshape(-1,2);reference=areas[g];valid=np.abs(reference)>.05;v=area(p,tri[g]);ratio=v[valid]/reference[valid]
     if o['opacity']>.01:
      flip=int((ratio<-.0001).sum());deg=int((np.abs(v[valid])<1e-4).sum());minratio=min(minratio,float(ratio.min()))
      if flip or deg:bad.append(dict(mesh=geo[g]['name'],inverted=flip,degenerate=deg))
      bounds=[min(bounds[0],float(p[:,0].min())),min(bounds[1],float(p[:,1].min())),max(bounds[2],float(p[:,0].max())),max(bounds[3],float(p[:,1].max()))]
    rows.append(dict(frame=int(pose['name'].split('_')[1]),minimum_area_ratio=minratio,issues=bad,visible_vertex_bounds=bounds))
   print('EVALUATED',len(rows),flush=True)
  report=dict(frames=len(rows),native_interpolation=True,source_area_threshold_twice_px2=.05,total_meshes=len(geo),inverted_triangles=sum(b['inverted'] for r in rows for b in r['issues']),degenerate_triangles=sum(b['degenerate'] for r in rows for b in r['issues']),rows=rows)
  (O/'native-all-frame-audit-validated.json').write_text(json.dumps(report,indent=2));print('AUDIT',report['inverted_triangles'],report['degenerate_triangles'],flush=True)

asyncio.run(main())
