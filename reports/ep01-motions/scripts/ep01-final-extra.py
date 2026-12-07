"""Fresh final-model shoulder regression and explicit face-yaw video poses."""
import sys,json,asyncio,hashlib,math
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'ep01-results';A=O/'audit';source=O/'secchan_ep01_front.cmo3';sha=hashlib.sha256(source.read_bytes()).hexdigest();suffix=sha[:12]
def area(p,t):
 a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]];d=b-a;e=c-a;return d[:,0]*e[:,1]-d[:,1]*e[:,0]
async def main():
 U=json.loads((O/'state.json').read_text())['uid'];poses=json.loads((A/'shoulder-regression-poses.json').read_text());proof=json.loads((A/'front-geometry-equivalence.json').read_text());assert proof['cmo3_sha256']==sha
 async with m.client() as s:
  inv=await m.call(s,'objects',dict(document_uid=U));(A/'final-front-parameters.json').write_text(json.dumps(inv['parameters'],ensure_ascii=False,indent=2));geo=json.loads((A/'front-mesh-topology.json').read_text());tri={g:np.array(o['indices']).reshape(-1,3) for g,o in geo.items()};refs={g:area(np.array(o['source_positions']).reshape(-1,2),tri[g]) for g,o in geo.items()};selected=[g['canonical'] for g in proof['groups']];rows=[]
  for start in range(0,len(poses),40):
   r=await s.call_tool('cubism_native_evaluate',dict(document_uid=U,object_guids=selected,poses=poses[start:start+40],base_pose='default'))
   if r.isError:raise RuntimeError(str(r.content))
   data=r.structuredContent if r.structuredContent is not None else json.loads(r.content[0].text)
   for pose in data['poses']:
    issues=[]
    for ob in pose['objects']:
     g=ob['guid']
     if ob['opacity']<=.01 or not geo[g]['visible']:continue
     p=np.array(ob['canvas_positions']).reshape(-1,2);valid=np.abs(refs[g])>.05;cur=area(p,tri[g]);ratio=cur[valid]/refs[g][valid];ni=int((ratio<-.0001).sum());nd=int((np.abs(cur[valid])<1e-4).sum())
     if ni or nd:issues.append(dict(mesh=geo[g]['name'],inverted=ni,degenerate=nd))
    rows.append(dict(pose=pose['name'],issues=issues))
   print('SHOULDER GEOMETRY',len(rows),'/',len(poses),flush=True)
  directory=O/'renders'/('shoulder-regression-final-'+suffix)
  await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=str(directory),poses=poses,base_pose='default',request_id='ep01-shoulder-final-'+suffix,width=896,height=896)))
  (A/'shoulder-final-geometry.json').write_text(json.dumps(dict(cmo3_sha256=sha,samples=len(rows),inverted_triangles=sum(x['inverted'] for r in rows for x in r['issues']),degenerate_triangles=sum(x['degenerate'] for r in rows for x in r['issues']),render_directory=str(directory),chair='final static splayed legs; shoulder comparison crop excludes chair legs',rows=rows),indent=2))
  yaw=[]
  for f in range(241):
   t=f/30;v=30*math.sin(math.pi*t/4);yaw.append(dict(name=f'frame_{f:03d}',parameters={'ParamAngleX':v,'ExExerciseActive':1,'ExHandsLap':1,'ExArmArtR':4,'ExArmArtL':4}))
  directory=O/'renders'/('head-roundtrip-final-'+suffix)
  await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=str(directory),poses=yaw,base_pose='default',request_id='ep01-head-roundtrip-final-'+suffix,width=896,height=896)))
  (A/'head-roundtrip-final.json').write_text(json.dumps(dict(cmo3_sha256=sha,fps=30,video_frames=240,native_samples=241,duration=8,render_directory=str(directory),poses=yaw),indent=2))
  extra=[dict(name='head_'+str(v).replace('-','m'),parameters={'ParamAngleX':v}) for v in [-30,-15,0,15,30]]
  for p in ['ParamEyeROpen','ParamEyeLOpen','ParamMouthOpenY','ParamBreath','ExElbowR','ExElbowL']:
   for v in [0,.5,1] if not p.startswith('Ex') else [0,15,30]:extra.append(dict(name=p+'_'+str(v).replace('.','_'),parameters={p:v}))
  directory=O/'renders'/('regression-extremes-final-'+suffix);await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=str(directory),poses=extra,base_pose='default',request_id='ep01-regression-extremes-final-'+suffix,width=896,height=896)));(A/'regression-extremes-final.json').write_text(json.dumps(dict(cmo3_sha256=sha,render_directory=str(directory),poses=extra),indent=2))
  print('FINAL EXTRA RENDERS COMPLETE',flush=True)
asyncio.run(main())
