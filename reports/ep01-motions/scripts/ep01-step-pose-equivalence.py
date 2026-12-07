import json,struct,hashlib
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');rows=[]
def bits(v):return struct.pack('<f',float(v)+0.)
for seg in json.loads((O/'motions/index.json').read_text()):
 if seg['model']!='front':continue
 a=json.loads((O/'revisions/r5-linear/motions'/seg['poses']).read_text());b=json.loads((O/'motions'/seg['poses']).read_text());assert len(a)==len(b);h1=hashlib.sha256();h2=hashlib.sha256();err=0.
 for x,y in zip(a,b):
  assert x['parameters'].keys()==y['parameters'].keys()
  for p in sorted(x['parameters']):
   v,w=x['parameters'][p],y['parameters'][p];err=max(err,abs(v-w));h1.update(p.encode()+bits(v));h2.update(p.encode()+bits(w));assert bits(v)==bits(w),(seg['name'],x['name'],p,v,w)
 assert h1.hexdigest()==h2.hexdigest();rows.append(dict(segment=seg['name'],frames=len(a),maximum_numeric_difference=err,float32_pose_sha256=h1.hexdigest(),identical_to_geometry_and_raster_audited_pose_values=True,stepped_parameters=seg['stepped_parameters']))
data=dict(status='PASS',scope='Actual integer 30fps CAN3 samples before/after changing discrete tracks to STEP; every render input is float32-identical; geometry/raster evidence remains applicable',front_segments=len(rows),front_samples=sum(r['frames'] for r in rows),rows=rows);(O/'audit/r5-step-pose-equivalence.json').write_text(json.dumps(data,indent=2));print('STEP CURVES SAME AUDITED POSES',data['front_samples'],flush=True)
