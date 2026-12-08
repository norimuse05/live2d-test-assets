exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import math
BODY='468cede6-3da4-4798-953d-ce4f13102a00';BREATH='f87ab7c2-80df-4394-9f3c-b9e554d1a516'
def smooth(z):z=np.clip(z,0,1);return z*z*(3-2*z)
def twist_correct(xy,q):
 x,y=xy.T;left=4*q if q>=0 else -12*q;right=-12*q if q>=0 else 4*q;center=8*q
 dx=np.where(x<=896,left+(center-left)*smooth((x-790)/106),center+(right-center)*smooth((x-896)/104));arm=smooth((abs(x-896)-45)/65);waist=smooth((1070-y)/360);head=smooth((y-430)/100);dx=head*dx*(arm+(1-arm)*waist)+(1-head)*center;xy[:,0]+=dx;return xy
def shrug_correct(xy,q):
 x,y=xy.T;arm=smooth(abs(x-896)/64);neck=smooth((y-480)/30);waist=smooth((1070-y)/270);xy[:,1]-=16*q*neck*(arm+(1-arm)*.35*waist);return xy
async def setwarp(s,u,g,canvas,fn,pid,identity=False):
 o=await raw(s,'object',dict(document_uid=u,object_guid=g));zero=next(f for f in o['forms'] if kv(f).get(pid)==0);base=np.array(zero['positions']).reshape(-1,2);A=np.linalg.lstsq(np.c_[canvas,np.ones(len(canvas))],base,rcond=None)[0];res=float(np.max(abs(np.c_[canvas,np.ones(len(canvas))]@A-base)));assert res<.003,res
 for f in o['forms']:
  v=kv(f)[pid]
  if v==0:continue
  local=base if identity else np.c_[fn(canvas.copy(),v),np.ones(len(canvas))]@A;await m.call(s,'set_form_positions',dict(document_uid=u,object_guid=g,form_guid=f['guid'],positions=local.reshape(-1).tolist(),compact=True))
 return dict(canvas_to_parent=A.tolist(),zero_form_sha256=digest(zero),parent_fit_residual=res)
async def main():
 T=O/'stage2c';T.mkdir(exist_ok=True);states=read(O/'stage2-state.json');u=states['front'];rig=read(O/'round2-rig.json');oldbend=rig['MR2_TorsoSideBend']['guid'];turn=rig['MR2_TorsoTwist']['guid'];shrug=rig['MR2_ShoulderShrug']['guid'];originals=[o for o in read(O/'baseline/front-inventory.json')['objects'] if o['parent_guid']==BREATH]
 async with m.client() as s:
  inv=await m.call(s,'objects',dict(document_uid=u));assert all(abs(p['current']-p['default'])<1e-5 for p in inv['parameters']),[(p['id'],p['current'],p['default']) for p in inv['parameters'] if abs(p['current']-p['default'])>1e-5]
  await m.call(s,'reparent',dict(document_uid=u,object_guid=BREATH,parent_guid=BODY))
  rot=(await m.call(s,'create_rotation',dict(document_uid=u,name='MR2_TorsoSideBend_Rotation',x=896,y=1070,handle_length=100)))['guid'];await m.call(s,'reparent',dict(document_uid=u,object_guid=rot,parent_guid=BREATH));r0=(await raw(s,'object',dict(document_uid=u,object_guid=rot)))['forms'][0]['rotation'];await m.call(s,'add_parameter_keys',dict(document_uid=u,object_guid=rot,parameter_id='ExTorsoSideBend',values=[-1,-.5,0,.5,1]))
  for f in (await raw(s,'object',dict(document_uid=u,object_guid=rot)))['forms']:
   v=kv(f)['ExTorsoSideBend']
   if v!=0:await m.call(s,'set_form_properties',dict(document_uid=u,object_guid=rot,form_guid=f['guid'],properties=dict(r0,angle=r0['angle']+6*v),compact=True))
  await m.call(s,'reparent',dict(document_uid=u,object_guid=turn,parent_guid=rot))
  twist=await setwarp(s,u,turn,np.array(rig['MR2_TorsoTwist']['canvas']),twist_correct,'ExTorsoTwist');blank=await setwarp(s,u,shrug,np.array(rig['MR2_ShoulderShrug']['canvas']),shrug_correct,'ExShoulderShrug',identity=True)
  for i,o in enumerate(originals):
   await m.call(s,'reparent',dict(document_uid=u,object_guid=o['guid'],parent_guid=shrug))
   if i%10==0:print('REATTACH UPPERBODY',i,len(originals),flush=True)
  await m.call(s,'rename_object',dict(document_uid=u,object_guid=oldbend,name='MR2_archived_bend_prototype_empty'));await m.call(s,'set_visibility',dict(document_uid=u,object_guid=oldbend,visible=False))
  rig['MR2_TorsoSideBend_prototype']=rig.pop('MR2_TorsoSideBend');rig['MR2_TorsoSideBend_Rotation']=dict(guid=rot,parameter='ExTorsoSideBend',keys=[-1,-.5,0,.5,1],nominal_degrees=6,neutral_rotation=r0,parent_guid=BREATH);rig['MR2_TorsoTwist'].update(**twist,parent_guid=rot,description='Non-affine chest width; constant arm translations avoid rotating-arm versus warp-arm seams.');rig['MR2_ShoulderShrug'].update(**blank,parent_guid=turn,status='neutral placeholder until stage3c');put(O/'round2-rig.json',rig)
  path=T/'secchan_round2_step02_trunk_corrected.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));put(T/'model.json',dict(path=str(path),sha256=sha(path),stage='2c'));put(O/'stage2c-state.json',states)
  for name in ['demo-poses.json','demo-timeline.json']:put(T/name,read(O/'stage2'/name))
  root=O/'renders/stage2c-demo';await render(s,u,root,read(T/'demo-poses.json'));put(T/'demo-render.json',dict(directory=str(root)));put(T/'hierarchy-correction.json',dict(replaced_rigid_hierarchy='Body_tilt -> warps -> Breath(rotation) -> original branches',corrected_hierarchy='Body_tilt -> Breath(rotation) -> SideBend(rotation) -> Twist(warp) -> Shrug(neutral warp) -> original branches',reattached_original_children=[dict(name=o['name'],guid=o['guid'],type=o['type']) for o in originals],empty_archived_deformer=oldbend,all_character_materials_untouched=True));await m.call(s,'release_renderers',dict(document_uid=u));print('CORRECTED TRUNK SAVED',len(originals),flush=True)
if __name__=='__main__':asyncio.run(main())
