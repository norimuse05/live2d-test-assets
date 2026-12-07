"""Deterministic EP01 timing; actual preview samples the same piecewise-linear curves as CAN3."""
import json,math
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');FPS=30
SECTIONS=[('intro','はじめに',90),('01_breath','深呼吸',40),('02_neck','首回し',40),('03_shoulders','肩回し',40),('04_wrists_grip','手首回し・グーパー',40),('05_forward_raise','腕上げ（前）',50),('06_elbows','肘の曲げ伸ばし',50),('07_ankle_pumps','足首パンプ',60),('08_knee','膝の伸ばし',60),('09_heel_march','かかと上げ・足踏み',50),('10_cooldown','クールダウン深呼吸',40),('closing','おわりに',40)]
def smooth(a):a=max(0,min(1,a));return a*a*(3-2*a)
def window(t,start,end):return smooth(t-start)*smooth(end-t)
def cycles(t,start,count,period):
 if t<start or t>start+count*period:return 0
 return (1-math.cos((t-start)*2*math.pi/period))/2
def desired(n,t,offset):
 absolute=t+offset;p={'ParamBreath':cycles(absolute,0,1000,4),'ParamEyeROpen':1.,'ParamEyeLOpen':1.,'ExHandsLap':1.}
 phase=absolute%4
 blink=1-min(1,max(0,1-abs(phase-3.5)/.1))
 p.update(ParamEyeROpen=blink,ParamEyeLOpen=blink)
 if n=='01_breath':
  w=(1-smooth(t/3))+smooth((t-35)/5);p['ParamBreath']=cycles(t,6,3,8)*(1-w)+p['ParamBreath']*w
 elif n=='02_neck':
  p['ParamAngleX']=0.;p['ParamAngleY']=0.
  for start,sign in [(6,1),(18,-1)]:
   if start<=t<=start+8:
    phase=(t-start)*math.pi
    p['ParamAngleX']=24*math.sin(phase)*sign;p['ParamAngleY']=9*(math.cos(phase)-1)/2
 elif n=='03_shoulders':
  hold=window(t,4,30);p['ExHandsLap']=1-window(t,2,33);p['ExShoulderPose']=hold;p['ExShoulderCircleX']=0.;p['ExShoulderCircleY']=0.
  for start,sign in [(8,1),(18,-1)]:
   if start<=t<=start+8:
    ph=(t-start)*math.pi;p['ExShoulderCircleX']=math.sin(ph)*sign;p['ExShoulderCircleY']=(math.cos(ph)-1)/2
 elif n=='04_wrists_grip':
  hold=window(t,3,35);p['ExHandsLap']=1-window(t,1,38)
  for side in ['R','L']:
   p['ExArmFront'+side]=30*hold;p['ExWristRoll'+side]=0;p['ExWristPitch'+side]=0;p['ExHandClose'+side]=0
   for start,sign in [(6,1),(16,-1)]:
    if start<=t<=start+8:
     ph=(t-start)*math.pi;p['ExWristRoll'+side]=18*math.sin(ph)*sign;p['ExWristPitch'+side]=.75*(math.cos(ph)-1)/2
   p['ExHandClose'+side]=cycles(t,25,4,2)
 elif n=='05_forward_raise':
  p['ExHandsLap']=1-window(t,5,24)
  for side in ['R','L']:p['ExArmFront'+side]=30*cycles(t,8,6,2)
 elif n=='06_elbows':
  hold=window(t,4,26);bend=cycles(t,8,6,2);p['ExHandsLap']=1-window(t,2,29);p['ExShoulderPose']=bend
  for side in ['R','L']:p['ExArmFront'+side]=30*hold
 elif n=='07_ankle_pumps':
  for side in ['R','L']:p['ExToeUp'+side]=cycles(t,6,8,2);p['ExHeelUp'+side]=cycles(t,26,8,2)
 elif n=='08_knee':
  p['ExKneeR']=30*cycles(t,6 if t<30 else 36,4,4)
 elif n=='09_heel_march':
  for side in ['R','L']:p['ExHeelUp'+side]=cycles(t,6,8,2);p['ExMarch'+side]=0.
  if 28<=t<36:
   step=min(7,int(t-28));side='R' if step%2==0 else 'L';p['ExMarch'+side]=math.sin((t-28-step)*math.pi)**2
 elif n=='10_cooldown':
  arms=cycles(t,5,3,8);p['ParamBreath']=arms;p['ExHandsLap']=1-window(t,2,33)
  for side in ['R','L']:
   p['ExArmRaise'+side]=30*arms;phase=(t-5)%8;p['ExElbow'+side]=6*math.sin((phase-4)*math.pi/4)**2 if 5<=t<=29 and phase>=4 else 0
  if 33<=t<=38:p['ParamEyeROpen']=p['ParamEyeLOpen']=0.
 p['ExExerciseActive']=(1. if t<3 or t>=31 else 0.) if n=='10_cooldown' else 1.
 for pid in ['ExHandCloseR','ExHandCloseL']:
  if pid in p:p[pid]=1. if p[pid]>=.5 else 0.
 return p
def compact(keys):
 out=[]
 for f,v in keys:
  out.append([f,round(float(v),6)])
  while len(out)>=3:
   (a,x),(b,y),(c,z)=out[-3:]
   if abs(y-(x+(z-x)*(b-a)/(c-a)))<5e-7:out.pop(-2)
   else:break
 return out
def interp(keys,f):
 import bisect
 i=max(0,min(len(keys)-2,bisect.bisect_right([k[0] for k in keys],f)-1));a,x=keys[i];b,y=keys[i+1];return round(x+(y-x)*(f-a)/(b-a),6)

def stepcompact(keys):
 out=[keys[0]]
 for f,v in keys[1:]:
  if v!=out[-1][1]:out.append([f,v])
 if out[-1][0]!=keys[-1][0]:out.append(keys[-1])
 return out
def generate():
 segments=[];offset=0
 for name,label,duration in SECTIONS:
  N=duration*30;sampled={f:desired(name,f/30,offset) for f in range(0,N+1,3)};pids=sorted(set(k for p in sampled.values() for k in p))
  tracks={p:compact([(f,v.get(p,0)) for f,v in sampled.items()]) for p in pids}
  # Place pose switches on adjacent integer frames, preventing a multi-frame double hand.
  for p in ['ExHandCloseR','ExHandCloseL','ExExerciseActive']:
   if p in tracks:tracks[p]=compact([(f,desired(name,f/30,offset).get(p,0)) for f in range(N+1)])
  frames=[]
  for f in range(N+1):
   values={p:interp(k,f) if len(k)>1 else k[0][1] for p,k in tracks.items()};frames.append(dict(name=f'frame_{f:05d}',parameters=values))
  # Texture choice is discrete; deformation remains on continuous public controls.
  # Derive from the same 3-decimal curve values that the Native CAN3 actually stores.
  for side in ['R','L']:
   art='ExArmArt'+side;selection=[]
   for f,pose in enumerate(frames):
    v=pose['parameters'];front=round(v.get('ExArmFront'+side,0),3);elbow=round(v.get('ExShoulderPose',0),3);lap=round(v.get('ExHandsLap',0),3);p=front/15+(3-front/15)*elbow;chosen=4 if lap>=.5 and front==0 and elbow==0 else min(3,max(0,int(p+.5)));pose['parameters'][art]=chosen;selection.append([f,chosen])
   tracks[art]=stepcompact(selection)
   for joint in ['Wrist','Elbow']:
    pid='Ex'+joint+'Cover'+side;keys=[]
    for f,pose in enumerate(frames):
     v=pose['parameters'];front=round(v.get('ExArmFront'+side,0),3);elbow=round(v.get('ExShoulderPose',0),3);active=round(v.get('ExExerciseActive',0),3)
     on=active==1 and ((front>0 or elbow>0) if joint=='Wrist' else (elbow>0 if front==30 else elbow>.625))
     pose['parameters'][pid]=int(on);keys.append([f,int(on)])
    tracks[pid]=stepcompact(keys)
  row=dict(name=name,label=label,duration=duration,global_start=offset,frames=N+1,tracks=tracks,poses=frames)
  if name=='08_knee':row['side_switch_frame']=900
  segments.append(row);offset+=duration
 (O/'motion-plan.json').write_text(json.dumps(dict(fps=FPS,total_duration=offset,segments=segments),ensure_ascii=False));print('PLAN',len(segments),offset,flush=True)
if __name__=='__main__':generate()
