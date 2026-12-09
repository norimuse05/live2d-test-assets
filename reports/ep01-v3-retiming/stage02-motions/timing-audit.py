exec(open('tmp/mr2-common.py',encoding='utf-8').read())
T=Path(r'C:\live2d-test\ep01-v3-retiming');idx=read(T/'motions/index.json');oldidx={s['name']:s for s in read(E/'motions/index.json')};out=[];ranges=[];holds=[];march=[]
circle={'02_neck':('ParamAngleX','ParamAngleY',24,9),'03_shoulders':('ExShoulderCircleX','ExShoulderCircleY',1,1),'04_wrists_grip':('ExWristRollR','ExWristPitchR',18,.75)}
main={'01_breath':'ParamBreath','05_forward_raise':'ExArmFrontR','06_elbows':'ExShoulderPose','08_knee_right':'ExKneeR','08_knee_left':'ExKneeR','10_cooldown':'ParamBreath'}
for s in idx:
 poses=read(T/'motions'/s['poses']);p=[x['parameters'] for x in poses];old=read(E/'motions'/oldidx[s['name']]['poses'])
 for pid in p[0]:
  vals=np.array([r[pid] for r in p]);oldvals=np.array([r['parameters'].get(pid,0) for r in old]);zero=pid in ['ExTorsoTwist','ExTorsoSideBend','ExShoulderShrug','ExTwistFaceDetail'];ok=bool(np.all(abs(vals)<1e-8)) if zero else bool(vals.min()>=oldvals.min()-.002 and vals.max()<=oldvals.max()+.002);ranges.append(dict(segment=s['name'],parameter=pid,minimum=float(vals.min()),maximum=float(vals.max()),source_minimum=float(oldvals.min()),source_maximum=float(oldvals.max()),within_source_amplitude=ok));assert ok,(s['name'],pid)
 groups=sorted(set(e['group'] for e in s['events']))
 for g in groups:
  es=[e for e in s['events'] if e['group']==g];start=round(es[0]['local_onset']*30);end=round((es[-1]['local_onset']+es[-1]['period'])*30);a=p[start:end+1];target=es[0]['period'];n=len(es);name=s['name'];row=dict(segment=name,group=g,target_period_seconds=target,expected_repetitions=n)
  if name in circle and not (name=='04_wrists_grip' and g==3):
   xp,yp,ampx,ampy=circle[name];ang=np.unwrap(np.arctan2([r[xp]/ampx for r in a],[1+2*r[yp]/ampy for r in a]));ang=ang-ang[0];ang*=1 if ang[-1]>=0 else -1;turns=float(ang[-1]/(2*np.pi));times=[float(np.interp(2*np.pi*i,np.maximum.accumulate(ang),np.arange(len(a))/30)) for i in range(n+1)];periods=np.diff(times);row.update(method='Unwrapped atan2 of both Native circle controls',actual_repetitions=turns,measured_periods=periods.tolist());assert abs(turns-n)<.001
  else:
   pid=main.get(name)
   if name=='04_wrists_grip':pid='ExHandCloseR'
   if name=='07_ankle_pumps':pid='ExToeUpR' if g==1 else 'ExHeelUpR'
   if name=='09_heel_march':pid='ExHeelUpR' if g==1 else None
   v=np.array([r.get(pid,0) if pid else r.get('ExMarchR',0)+r.get('ExMarchL',0) for r in a]);mask=v>=v.max()-1e-6;runs=[];begin=None
   for i,b in enumerate(np.r_[mask,False]):
    if b and begin is None:begin=i
    if not b and begin is not None:runs.append((begin,i-1));begin=None
   assert len(runs)==n,(name,g,len(runs),n);peaks=np.array([(lo+hi)/2/30 for lo,hi in runs]);periods=np.diff(peaks);row.update(method='Native peak plateaux / successive peak centers',parameter=pid or 'ExMarchR+ExMarchL',actual_repetitions=len(runs),measured_periods=periods.tolist())
   if es[0]['hold_start'] is not None:
    measures=[]
    for e,(lo,hi) in zip(es,runs):
     peakstart=(start+lo)/30;peakend=(start+hi)/30;d=dict(repetition=e['repetition'],raise_seconds=peakstart-e['local_onset'],hold_seconds=peakend-peakstart,lower_seconds=e['local_onset']+target-peakend);measures.append(d);assert abs(d['hold_seconds']-1)<.034;holds.append(dict(segment=name,model=s['model'],group=g,repetition=e['repetition'],first_frame=start+lo,last_frame=start+hi,expected_hold_seconds=1))
    row['phase_measurements']=measures
   if name=='09_heel_march' and g==2:
    for j,(lo,hi) in enumerate(runs):r=a[(lo+hi)//2];march.append('R' if r['ExMarchR']>r['ExMarchL'] else 'L')
  row['maximum_period_relative_error']=float(max(abs(np.array(row['measured_periods'])/target-1),default=0));assert row['maximum_period_relative_error']<=.03;out.append(row)
assert march==['R','L']*4,march
put(T/'timing-audit.json',dict(total_seconds=sum(s['duration'] for s in idx),timeline_samples=sum(s['frames'] for s in idx),maximum_native_readback_error=max(s['maximum_readback_error'] for s in idx),groups=out,march_peak_order=march,range_checks=ranges,all_source_amplitudes_preserved=True));put(T/'hold-events.json',holds);print('TIMING VERIFIED',len(out),'groups',len(holds),'holds',march,flush=True)
