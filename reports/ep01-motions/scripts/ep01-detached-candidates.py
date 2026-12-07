import json
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');data=json.loads((O/'audit/all-frame-raster-candidates.json').read_text());seen=set();rows=[]
for r in data['frames']:
 if r['model']!='front' or r['pose'] in seen:continue
 seen.add(r['pose']);items=[c for c in r['foreground_components'][1:] if c['area']>=150 and c['bbox'][3]<650]
 if items:rows.append(dict(segment=r['segment'],frame=r['frame'],pose=r['pose'],components=items))
(O/'audit/detached-upper-body-candidates.json').write_text(json.dumps(dict(status='CANDIDATES; 4-neighbour alpha>=128 may split touching diagonal edges and static props; visual judgement required',distinct_poses=len(rows),rows=rows),indent=2));print('DETACHED UPPER BODY CANDIDATES',len(rows));print(json.dumps(rows[:8],indent=2))
