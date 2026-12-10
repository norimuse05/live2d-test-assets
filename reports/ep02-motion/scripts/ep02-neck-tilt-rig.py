exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import math
B=Path(r'C:\live2d-test\ep02-motion');T=B/'neck-tilt';U=read(B/'state.json')['document_uid'];G='6dff4896-34cd-42dc-8f06-6cb249433c39'
async def main():
 T.mkdir(exist_ok=True)
 async with m.client() as s:
  old=await raw(s,'object',dict(document_uid=U,object_guid=G));put(T/'head-warp-before.json',old)
  base=read(B/'neck-turn/static-poses.json')[2]['parameters'];ds={o['name']:o['guid'] for o in read(B/'inventory.json')['objects']};check=[ds[n] for n in ['face','glasses','hair_front','hair_back','neck']]
  before=await raw(s,'evaluate',dict(document_uid=U,object_guids=check,poses=[dict(name='z'+str(z),parameters=dict(base,ParamAngleZ=z)) for z in [0,-10,10]],base_pose='default'));put(T/'existing-z-evaluation.json',before)
  first={o['guid']:o['canvas_positions'] for o in before['poses'][0]['objects']}
  active=max(float(np.max(abs(np.array(o['canvas_positions'])-np.array(first[o['guid']])))) for p in before['poses'][1:] for o in p['objects']);assert active<1e-5,('Existing Z motion present; use that instead',active)
  # Existing Z parameter is present, but no head movement is bound to it.
  # Add lateral tilt to the existing head warp, fixing its lower grid edge.
  f0=next(f for f in old['forms'] if all(v==0 for d in f['keys'] for v in d.values()));local=np.array(f0['positions']).reshape(-1,2)
  ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=[G],poses=[dict(name='zero',parameters=base)],base_pose='default'));put(T/'warp-neutral-evaluation.json',ev);canvas=np.array(ev['poses'][0]['objects'][0]['canvas_positions']).reshape(-1,2);assert canvas.shape==local.shape,(canvas.shape,local.shape)
  A=np.linalg.lstsq(np.c_[local,np.ones(len(local))],canvas,rcond=None)[0];inv=np.linalg.inv(np.vstack([A.T,[0,0,1]]));error=float(np.max(abs(np.c_[local,np.ones(len(local))]@A-canvas)));assert error<.001,error
  await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=G,parameter_id='ParamAngleZ',values=[-10,0,10]));updated=await raw(s,'object',dict(document_uid=U,object_guid=G));changed=0
  for f in updated['forms']:
   vals={k:v for d in f['keys'] for k,v in d.items()};z=vals.get('ParamAngleZ',0)
   if z==0:continue
   xy=np.c_[np.array(f['positions']).reshape(-1,2),np.ones(len(local))]@A;theta=math.radians(z);c,sn=math.cos(theta),math.sin(theta);p=xy-[894,498];rot=np.c_[p[:,0]*c-p[:,1]*sn,p[:,0]*sn+p[:,1]*c]+[894,498];weight=np.clip((498-canvas[:,1])/65,0,1);weight=weight*weight*(3-2*weight);dest=xy+(rot-xy)*weight[:,None];new=np.c_[dest,np.ones(len(dest))]@inv.T
   await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=G,form_guid=f['guid'],positions=new[:,:2].reshape(-1).tolist(),compact=True));changed+=1
  put(T/'implementation.json',dict(existing_Z_head_displacement_native=active,parameter_created=False,modified_existing_deformer=G,added_keys=[-10,0,10],forms_modified=changed,affine_residual_native=error,pivot_native=[894,498],lower_grid_fixed=True,original_yaw_pitch_preserved_at_Z0=True))
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_ep02_step02_neck_tilt.cmo3')))
  ps=[dict(name='right',parameters=dict(base,ParamAngleX=0,ParamAngleY=0,ParamAngleZ=-10)),dict(name='right_mid',parameters=dict(base,ParamAngleX=0,ParamAngleY=0,ParamAngleZ=-5)),dict(name='front',parameters=base),dict(name='left_mid',parameters=dict(base,ParamAngleX=0,ParamAngleY=0,ParamAngleZ=5)),dict(name='left',parameters=dict(base,ParamAngleX=0,ParamAngleY=0,ParamAngleZ=10))]
  await render(s,U,T/'static',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));put(T/'static-poses.json',ps)
 font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',18);contact=Image.new('RGB',(5*350,450),'#F7F3E9');d=ImageDraw.Draw(contact)
 for i,p in enumerate(ps):
  im=Image.open(T/'static'/(p['name']+'.png')).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT);out=full(im);out.save(T/('mirror-'+p['name']+'.png'));contact.paste(out.crop((790,120,1140,530)),(i*350,0));d.text((i*350+5,415),p['name']+' Z='+str(p['parameters']['ParamAngleZ']),font=font,fill='#203020')
 contact.save(T/'static-contact.png');print('NECK TILT STATIC READY',changed,error,flush=True)
asyncio.run(main())
