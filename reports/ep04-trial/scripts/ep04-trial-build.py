exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import math
async def main():
 async with m.client() as s:
  inv=read(B/'inventory.json');ob={o['name']:o for o in inv['objects']};g=ob['foot_r']['guid'];old=read(B/'objects/foot_r.json')
  src=np.array(old['source_positions']).reshape(-1,2);local=np.array(old['forms'][0]['positions']).reshape(-1,2)
  A=np.linalg.lstsq(np.c_[src,np.ones(len(src))],local,rcond=None)[0];err=float(np.max(abs(np.c_[src,np.ones(len(src))]@A-local)));assert err<.003,err
  await m.call(s,'create_parameter',dict(document_uid=U,id='ExTrialAnkleCircleR',name='EP04 trial right ankle circle',minimum=0,maximum=1,default_value=0))
  await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=g,parameter_id='ExTrialAnkleCircleR',values=[0,.25,.5,.75,1]))
  obj=await raw(s,'object',dict(document_uid=U,object_guid=g));weight=np.clip((src[:,1]-1500)/130,0,1);weight=weight*weight*(3-2*weight)
  changes=[]
  for f in obj['forms']:
   phase=kv(f)['ExTrialAnkleCircleR'];th=phase*2*math.pi;xy=src.copy()
   xy[:,0]+=32*math.sin(th)*weight;xy[:,1]-=24*(1-math.cos(th))*weight
   pos=np.c_[xy,np.ones(len(src))]@A
   await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=pos.reshape(-1).tolist(),compact=True))
   changes.append(dict(phase=phase,max_source_displacement=float(np.max(np.linalg.norm(xy-src,axis=1)))))
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_ep04_step02_ankle_candidate.cmo3')))
  put(B/'candidate-rig.json',dict(object_guid=g,parameter='ExTrialAnkleCircleR',keys=changes,method='ankle-proximal vertices anchored; smooth toe-side x/y morph over one phase; material and topology unchanged',local_affine_fit_max_error=err))
  base=read(B/'base.json');poses=[]
  for i in range(9):poses.append(dict(name=f'ankle_{i:02d}',parameters=dict(base,ExMarchR=.5,ExAnkleR=0,ExTrialAnkleCircleR=i/8)))
  await render(s,U,B/'ankle-probe',poses,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet(poses,B/'ankle-probe',B/'ankle-probe-contact.png',3)
  put(B/'ankle-probe-poses.json',poses);print('ANKLE CANDIDATE PROBE',len(poses),flush=True)
asyncio.run(main())
