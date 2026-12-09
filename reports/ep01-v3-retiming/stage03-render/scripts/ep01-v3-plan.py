exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import math,bisect
T=Path(r'C:\live2d-test\ep01-v3-retiming');T.mkdir(exist_ok=True)
STEP={'ExExerciseActive','ExHandCloseR','ExHandCloseL','ExArmArtR','ExArmArtL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
ZERO=['ExTorsoTwist','ExTorsoSideBend','ExShoulderShrug','ExTwistFaceDetail']
SPECS=[('intro','front',85,[]),('01_breath','front',51,[(20.7,3,8,6,8,None)]),('02_neck','front',58,[(8,4,5,6,2,None),(31,4,5,18,2,None)]),('03_shoulders','front',48,[(8,4,4,8,2,None),(27,4,4,18,2,None)]),('04_wrists_grip','front',56,[(6,4,4,6,2,None),(24.5,4,4,16,2,None),(45,4,2,25,2,None)]),('05_forward_raise','front',40,[(8,4,6,8,2,(2,1,3))]),('06_elbows','front',35,[(6,4,6,8,2,(2,1,3))]),('07_ankle_pumps','front',58,[(6,4,5,6,2,(1.5,1,2.5)),(32,4,5,26,2,(1.5,1,2.5))]),('08_knee_right','right',29,[(7,3,6,6,4,(2,1,3))]),('08_knee_left','left',31,[(2.5,3,6,6,4,(2,1,3))]),('09_heel_march','front',48,[(6,4,6,6,2,(2,1,3)),(36,8,1,28,1,None)]),('10_cooldown','front',37,[(6,3,8,5,8,None)]),('closing','front',28,[])]
# Whole-body preparation/return retain the original source trajectories. During
# the new repetitions only a single certified source cycle is reparameterized.
ANCHORS={'01_breath':[(0,0),(20.7,6),(44.7,30),(51,40)],'02_neck':[(0,0),(8,6),(28,14),(31,18),(51,26),(58,40)],'03_shoulders':[(0,0),(8,8),(24,16),(27,18),(43,26),(48,40)],'04_wrists_grip':[(0,0),(6,6),(22,14),(24.5,16),(40.5,24),(45,25),(53,33),(56,40)],'05_forward_raise':[(0,0),(8,8),(32,20),(40,50)],'06_elbows':[(0,0),(6,8),(30,20),(35,50)],'07_ankle_pumps':[(0,0),(6,6),(26,22),(32,26),(52,42),(58,60)],'08_knee_right':[(0,0),(7,6),(25,22),(29,30)],'08_knee_left':[(0,0),(2.5,6),(20.5,22),(31,30)],'09_heel_march':[(0,0),(6,6),(30,22),(36,28),(44,36),(48,50)],'10_cooldown':[(0,0),(6,5),(30,29),(37,40)]}
sources={r['name']:read(E/'motions'/r['poses']) for r in read(E/'motions/index.json')}
def at_source(n,t):
 rows=sources[n];ff=max(0,min(len(rows)-1,t*30));i=int(ff);j=min(i+1,len(rows)-1);a=rows[i]['parameters'];b=rows[j]['parameters'];f=ff-i
 return {k:(a[k] if k in STEP else a[k]+f*(b.get(k,a[k])-a[k])) for k in a}
def wave(t,period=4):return (1-math.cos(2*math.pi*t/period))/2
def pose(n,t,off,groups):
 anchors=ANCHORS.get(n,[(0,0),(1e5,0)]);a,b=anchors[0],anchors[-1]
 for a,b in zip(anchors,anchors[1:]):
  if a[0]<=t<=b[0]:break
 src=a[1]+(b[1]-a[1])*max(0,min(1,(t-a[0])/(b[0]-a[0])));active=None
 for start,count,period,oldstart,oldperiod,phases in groups:
  if start<=t<start+count*period:
   tau=(t-start)%period
   if phases:
    up,hold,down=phases;ph=.5*tau/up if tau<up else (.5 if tau<=up+hold else .5+.5*(tau-up-hold)/down)
   else:ph=tau/period
   src=oldstart+(t-start if n=='09_heel_march' and oldstart==28 else ph*oldperiod);active=(tau,period,phases);break
 p=at_source(n,src);p.update({k:0 for k in ZERO});absolute=t+off
 p['ParamBreath']=wave(absolute,4)
 for start,count,period,oldstart,oldperiod,phases in groups:
  if not phases:continue
  tau=t-start;end=count*period
  if -1<tau<end+1:
   up,hold,down=phases;center=up+hold/2;breath=(1+math.cos(2*math.pi*(tau-center)/period))/2;weight=max(0,min(1,tau+1,end+1-tau));weight=weight*weight*(3-2*weight);p['ParamBreath']=p['ParamBreath']*(1-weight)+breath*weight
 if n in ['01_breath','10_cooldown']:
  start,count,period,*_=groups[0]
  if start<=t<=start+count*period:p['ParamBreath']=wave(t-start,period)
  elif n=='01_breath':
   # Idle is a genuine normal breathing loop, not a barely changing still.
   anchor=start if t<start else start+count*period;p['ParamBreath']=wave(t-anchor,4)
   if t<1:
    w=t*t*(3-2*t);p['ParamBreath']=wave(absolute,4)*(1-w)+p['ParamBreath']*w
 phase=absolute%4;blink=1-min(1,max(0,1-abs(phase-3.5)/.1));p['ParamEyeLOpen']=p['ParamEyeROpen']=blink
 if n=='10_cooldown' and t>=33:p['ParamEyeLOpen']=p['ParamEyeROpen']=0 if t<36 else blink
 return {k:round(float(v),3) for k,v in p.items()}
segments=[];offset=0;checks=[]
for n,model,dur,groups in SPECS:
 poses=[dict(name=f'frame_{f:05d}',parameters=pose(n,f/30,offset,groups)) for f in range(dur*30+1)];events=[]
 for gi,(start,count,period,oldstart,oldperiod,phases) in enumerate(groups):
  for i in range(count):
   onset=start+i*period;events.append(dict(group=gi+1,repetition=i+1,local_onset=onset,global_onset=offset+onset,period=period,hold_start=(onset+phases[0]) if phases else None,hold_end=(onset+sum(phases[:2])) if phases else None,lower_start=(onset+sum(phases[:2])) if phases else None,source_cycle_start=oldstart,source_period=oldperiod));checks.append(dict(segment=n,group=gi+1,repetition=i+1,period_frames=round(period*30),period_seconds=period,target_seconds=period,relative_error=0))
 tracks={}
 for pid in sorted(poses[0]['parameters']):
  arr=[[i,p['parameters'][pid]] for i,p in enumerate(poses)];out=[]
  for f,v in arr:
   out.append([f,v])
   while len(out)>=3:
    (a,x),(b,y),(c,z)=out[-3:]
    if (pid in STEP and x==y==z) or (pid not in STEP and abs(y-(x+(z-x)*(b-a)/(c-a)))<1e-8):out.pop(-2)
    else:break
  tracks[pid]=out
 seg=dict(name=n,model=model,duration=dur,global_start=offset,preview_frames=dur*30,frames=dur*30+1,events=events,tracks=tracks);segments.append(seg);put(T/'plan'/f'{n}-poses.json',poses);offset+=dur
assert offset==604;put(T/'plan.json',dict(fps=30,total_duration=offset,segments=segments,zero_controls=ZERO));put(T/'period-plan.json',checks)
print('PLAN READY',offset,'seconds',len(segments),'segments',sum(s['frames'] for s in segments),'timeline samples',flush=True)
