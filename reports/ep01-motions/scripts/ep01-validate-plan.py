import json,math,sys
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');plan=json.loads((O/'motion-plan.json').read_text());segs={s['name']:s for s in plan['segments']};FPS=plan['fps'];checks=[]
def peaks(name,pid,start,end,threshold):
 poses=segs[name]['poses'];v=[p['parameters'].get(pid,0) for p in poses];found=[]
 for i in range(max(1,int(start*FPS)),min(len(v)-1,int(end*FPS))+1):
  if v[i]>=threshold and v[i]>v[i-1] and v[i]>=v[i+1]:found.append(i)
 return found
def add(label,actual,expected):
 checks.append(dict(label=label,actual=actual,expected=expected,passed=actual==expected));assert actual==expected,(label,actual,expected)
def winding(name,xid,yid,start,end,xscale,yscale):
 import numpy as np
 rows=segs[name]['poses'][int(start*FPS):int(end*FPS)+1];angles=np.unwrap([math.atan2(r['parameters'][xid]/xscale,1+2*r['parameters'][yid]/yscale) for r in rows]);return round(float((angles[-1]-angles[0])/(2*math.pi)))
add('deep breathing',len(peaks('01_breath','ParamBreath',6,30,.99)),3)
for start,end,direction in [(6,14,4),(18,26,-4)]:add('neck circles '+str(start),winding('02_neck','ParamAngleX','ParamAngleY',start,end,24,9),direction)
for start,end,direction in [(8,16,4),(18,26,-4)]:add('shoulder circles '+str(start),winding('03_shoulders','ExShoulderCircleX','ExShoulderCircleY',start,end,1,1),direction)
for start,end,direction in [(6,14,4),(16,24,-4)]:add('wrist circles '+str(start),winding('04_wrists_grip','ExWristRollR','ExWristPitchR',start,end,18,.75),direction)
v=[r['parameters'].get('ExHandCloseR',0) for r in segs['04_wrists_grip']['poses']];add('grip close',sum(a==0 and b==1 for a,b in zip(v,v[1:])),4);assert set(v)<={0,1}
add('forward raises',len(peaks('05_forward_raise','ExArmFrontR',8,20,29.9)),6)
add('elbow bends',len(peaks('06_elbows','ExShoulderPose',8,20,.99)),6)
for pid,start,end in [('ExToeUpR',6,22),('ExHeelUpR',26,42)]:add(pid,len(peaks('07_ankle_pumps',pid,start,end,.99)),8)
for start,end in [(6,22),(36,52)]:add('side knee '+str(start),len(peaks('08_knee','ExKneeR',start,end,29.9)),4)
add('heel raises',len(peaks('09_heel_march','ExHeelUpR',6,22,.99)),8)
add('march steps',sum(len(peaks('09_heel_march','ExMarch'+side,28,36,.99)) for side in ['R','L']),8)
add('cooldown breaths',len(peaks('10_cooldown','ExArmRaiseR',5,29,29.9)),3)
add('duration seconds',sum(s['duration'] for s in plan['segments']),600);add('preview frames',sum(s['frames']-1 for s in plan['segments']),18000)
report=dict(status='PASS',source='deterministic motion plan; native CAN3 readback is still a separate required check',checks=checks)
(O/'audit/motion-plan-counts.json').write_text(json.dumps(report,indent=2));print('PASS',len(checks),'motion-count checks')
