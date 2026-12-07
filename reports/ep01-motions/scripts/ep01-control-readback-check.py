import json
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');rows=[]
for seg in json.loads((O/'motions/index.json').read_text()):
 poses=json.loads((O/'motions'/seg['poses']).read_text());assert len(poses)==seg['frames'];invalid=[]
 if seg['model']=='front':
  for i,p in enumerate(poses):
   v=p['parameters']
   for side in ['R','L']:
    art=v['ExArmArt'+side];assert art in [0,1,2,3,4],(seg['name'],i,art)
    for part in ['Wrist','Elbow']:assert v['Ex'+part+'Cover'+side] in [0,1]
   assert v.get('ParamMouthOpenY',0)==0
 rows.append(dict(segment=seg['name'],samples=len(poses),native_curve_maximum_error=seg['maximum_timeline_error'],discrete_art_and_cover_parameters_verified=seg['model']=='front'))
report=dict(status='PASS',segments=len(rows),samples=sum(r['samples'] for r in rows),video_frames=sum(r['samples']-1 for r in rows),method='Actual Native CAN3 sampled at every integer 30fps frame; art selector integers 0..4, cover controls binary; original raw samples retained',rows=rows);assert report['video_frames']==18000;(O/'audit/discrete-controls-readback.json').write_text(json.dumps(report,indent=2));print('ACTUAL NATIVE CONTROLS PASS',report['samples'],flush=True)
