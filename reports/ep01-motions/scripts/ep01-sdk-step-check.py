import json
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');rows=[]
for row in json.loads((O/'motions/index.json').read_text()):
 if row['model']!='front':continue
 data=json.loads((O/'sdk/front/motions'/row['motion3']).read_text());checks=[]
 for c in data['Curves']:
  if c['Id'] not in row['stepped_parameters']:continue
  seg=c['Segments'];i=2;previous=seg[1];changing=0;counts={}
  while i<len(seg):
   code=seg[i];n=7 if code==1 else 3;piece=seg[i:i+n];value=piece[-1];counts[code]=counts.get(code,0)+1
   if value!=previous:assert code in [2,3],(row['name'],c['Id'],code,previous,value);changing+=1
   previous=value;i+=n
  assert i==len(seg);checks.append(dict(parameter=c['Id'],changing_segments=changing,segment_codes=counts))
 rows.append(dict(segment=row['name'],checks=checks))
(O/'audit/sdk-stepped-curves.json').write_text(json.dumps(dict(status='PASS',method='SDK motion3 changing discrete segments use step segment types; flat holds may be linear; original Native CAN3 integer samples independently verified',rows=rows),indent=2));print('SDK DISCRETE STEP CURVES PASS',len(rows),flush=True)
