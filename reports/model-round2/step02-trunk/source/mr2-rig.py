exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import math
BODY='468cede6-3da4-4798-953d-ce4f13102a00';BREATH='f87ab7c2-80df-4394-9f3c-b9e554d1a516'
def smooth(z):z=np.clip(z,0,1);return z*z*(3-2*z)
async def makewarp(s,u,name,parent,pid,values,fn):
 rigfile=O/'round2-rig.json';rig=read(rigfile) if rigfile.exists() else {}
 if name in rig:return rig[name]['guid']
 g=(await m.call(s,'create_warp',dict(document_uid=u,name=name,x=0,y=0,width=1792,height=1250,columns=24,rows=25,bezier_columns=4,bezier_rows=5)))['guid']
 obj=await raw(s,'object',dict(document_uid=u,object_guid=g));canvas=np.array(obj['forms'][0]['positions']).reshape(-1,2)
 await m.call(s,'reparent',dict(document_uid=u,object_guid=g,parent_guid=parent));obj=await raw(s,'object',dict(document_uid=u,object_guid=g));base=np.array(obj['forms'][0]['positions']).reshape(-1,2);A=np.linalg.lstsq(np.c_[canvas,np.ones(len(canvas))],base,rcond=None)[0];error=float(np.max(abs(np.c_[canvas,np.ones(len(canvas))]@A-base)));assert error<.003,error
 await m.call(s,'create_parameter',dict(document_uid=u,id=pid,name=name,minimum=min(values),maximum=max(values),default_value=0));await m.call(s,'add_parameter_keys',dict(document_uid=u,object_guid=g,parameter_id=pid,values=values))
 for f in (await raw(s,'object',dict(document_uid=u,object_guid=g)))['forms']:
  value=kv(f)[pid];out=fn(canvas.copy(),value);local=base if value==0 else np.c_[out,np.ones(len(out))]@A
  await m.call(s,'set_form_positions',dict(document_uid=u,object_guid=g,form_guid=f['guid'],positions=local.reshape(-1).tolist(),compact=True))
 rig[name]=dict(guid=g,parameter=pid,keys=values,canvas=canvas.tolist(),native_factory_neutral=base.tolist(),canvas_to_parent=A.tolist(),parent_fit_residual=error);put(rigfile,rig);return g
def bend(xy,q):
 x,y=xy.T;fade=smooth((1070-y)/330);a=math.radians(6)*q*fade;u=x-896;v=y-1070
 return np.c_[896+np.cos(a)*u-np.sin(a)*v,1070+np.sin(a)*u+np.cos(a)*v]
def twist(xy,q):
 x,y=xy.T;f=smooth((1070-y)/470);u=x-896;out=xy.copy()
 out[:,0]=896+u*(1-f*(.08*abs(q)+.12*q*np.tanh(u/70)))+20*q*f
 return out
def shrug(xy,q):
 x,y=xy.T;v=smooth((y-480)/70)*smooth((1020-y)/320);outer=.35+.65*smooth(abs(x-896)/180);xy[:,1]-=44*q*v*outer;return xy
async def main():
 stage=int(sys.argv[1]);states=read(O/f'stage{stage-1}-state.json');u=states['front'];out=O/f'stage{stage}';out.mkdir(exist_ok=True)
 async with m.client() as s:
  if stage==2:
   side=await makewarp(s,u,'MR2_TorsoSideBend',BODY,'ExTorsoSideBend',[-1,-.5,0,.5,1],bend)
   turn=await makewarp(s,u,'MR2_TorsoTwist',side,'ExTorsoTwist',[-1,-.5,0,.5,1],twist)
   await m.call(s,'reparent',dict(document_uid=u,object_guid=BREATH,parent_guid=turn))
  else:
   turn=read(O/'round2-rig.json')['MR2_TorsoTwist']['guid'];g=await makewarp(s,u,'MR2_ShoulderShrug',turn,'ExShoulderShrug',[0,.5,1],shrug);await m.call(s,'reparent',dict(document_uid=u,object_guid=BREATH,parent_guid=g))
  path=out/f'secchan_round2_step0{stage}_front.cmo3'
  if not path.exists():saved=await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));assert saved['saved']
  put(O/f'stage{stage}-state.json',states);put(out/'model.json',dict(path=str(path),sha256=sha(path),stage=stage))
  # 30 fps motion is sampled densely; repeated neutral/hold frames share exact pose PNGs.
  base={'ExExerciseActive':1,'ExHandsLap':1,'ExArmArtR':4,'ExArmArtL':4};timeline=[]
  if stage==2:
   keys=[(0,0,0),(1,0,0),(3,1,0),(4,1,0),(6,-1,0),(7,-1,0),(9,0,0),(11,0,1),(12,0,1),(14,0,-1),(15,0,-1),(17,0,0),(18,0,0)]
   for i in range(541):
    t=i/30;a,b=next(((a,b) for a,b in zip(keys,keys[1:]) if a[0]<=t<=b[0]),(keys[-2],keys[-1]));v=(t-a[0])/(b[0]-a[0]);v=v*v*(3-2*v);p=dict(base,ExTorsoTwist=a[1]+(b[1]-a[1])*v,ExTorsoSideBend=a[2]+(b[2]-a[2])*v);timeline.append(dict(frame=i,time=t,parameters=p))
  else:
   for i in range(271):
    t=i/30;cycle=t%3;q=float(smooth(cycle/.85)) if cycle<.85 else (1 if cycle<1.35 else (1-float(smooth((cycle-1.35)/.35)) if cycle<1.7 else 0));timeline.append(dict(frame=i,time=t,parameters=dict(base,ExShoulderShrug=q)))
  unique={}
  for r in timeline:
   name='p_'+digest(r['parameters'])[:20];r['pose']=name;unique[name]=dict(name=name,parameters=r['parameters'])
  poses=list(unique.values());extras=[dict(name='neutral',parameters=base)]
  if stage==2:
   for pid in ['ExTorsoTwist','ExTorsoSideBend']:
    for v in [-1,-.5,.5,1]:extras.append(dict(name=pid+('_m' if v<0 else '_p')+str(abs(v)).replace('.','_'),parameters=dict(base,**{pid:v})))
   for v in [-1,1]:extras.append(dict(name='sidebend_raised_'+str(v).replace('-','m'),parameters={'ExTorsoSideBend':v,'ExArmRaiseR':30,'ExArmRaiseL':30}))
  else:
   for v in [.5,1]:extras.append(dict(name='shrug_'+str(v).replace('.','_'),parameters=dict(base,ExShoulderShrug=v)))
   for pid in ['ExTorsoTwist','ExTorsoSideBend']:
    for v in [-.5,.5]:extras.append(dict(name='shrug_combo_'+pid+str(v).replace('-','m').replace('.','_'),parameters=dict(base,ExShoulderShrug=1,**{pid:v})))
  root=O/'renders'/f'stage{stage}-demo';await render(s,u,root,poses+extras);put(out/'demo-render.json',dict(directory=str(root)))
  put(out/'demo-timeline.json',timeline);put(out/'demo-poses.json',poses+extras);await m.call(s,'release_renderers',dict(document_uid=u))
  print('RIG SAVED AND DEMO RENDERED',stage,len(poses)+len(extras),flush=True)
if __name__=='__main__':asyncio.run(main())
