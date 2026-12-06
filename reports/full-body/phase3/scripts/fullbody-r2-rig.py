import sys,json,asyncio,math
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy.spatial import Delaunay,cKDTree
from scipy.interpolate import LinearNDInterpolator
from PIL import Image
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];DX,DY=384,128
A=json.loads((m.ROOT/'trial-a-v31-r2-results/final-geometry.json').read_text());KEYS=[0,15,22,26,30]
async def main():
 async with m.client() as s:
  d=await m.call(s,'objects',dict(document_uid=U));objs={o['name']:o['guid'] for o in d['objects']};existing={p['id']:p for p in d['parameters']};rig={}
  specs=[('ParamAngleX',-30,30,0),('ParamEyeROpen',0,1,1),('ParamEyeLOpen',0,1,1),('ParamMouthOpenY',0,1,0),('ParamBodyAngleX',-10,10,0),('ParamBreath',0,1,0)]
  for stem,lo,hi in [('ExArmRaise',0,30),('ExArmFront',0,30),('ExElbow',0,30),('ExKnee',0,30),('ExAnkle',-15,15)]:
   specs += [(stem+side,lo,hi,0) for side in ['R','L']]
  for pid,lo,hi,default in specs:
   if pid not in existing:await m.call(s,'create_parameter',dict(document_uid=U,id=pid,name=pid,minimum=lo,maximum=hi,default_value=default))
   elif (existing[pid]['minimum'],existing[pid]['maximum'],existing[pid]['default'])!=(lo,hi,default):await m.call(s,'update_parameter',dict(document_uid=U,id=pid,minimum=lo,maximum=hi,default_value=default))
  (O/'parameters.json').write_text(json.dumps([dict(id=p,minimum=lo,maximum=hi,default=de) for p,lo,hi,de in specs],indent=2))
  async def obj(g):return await m.call(s,'object',dict(document_uid=U,object_guid=g))
  async def parent(g,p):await m.call(s,'reparent',dict(document_uid=U,object_guid=g,parent_guid=p))
  async def rot(name,x,y,p=None):
   if name in objs:g=objs[name]
   else:g=(await m.call(s,'create_rotation',dict(document_uid=U,name=name,x=x+DX,y=y+DY)))['guid'];objs[name]=g
   if p:await parent(g,p)
   rig[name]=g;return g
  async def keys(g,pid,values):return await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=g,parameter_id=pid,values=values))
  async def props(g,f,**kw):await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=g,form_guid=f['guid'],properties=kw,compact=True))
  async def pos(g,f,p):await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=np.asarray(p).reshape(-1).tolist(),compact=True))
  # Stable draw order; props/chair never inherit character deformers.
  material=json.loads((O/'materials-audit.json').read_text())['meta']
  for n,md in material.items():
   o=await obj(objs[n]);
   for f in o['forms']:await props(objs[n],f,draw_order=md['z'],opacity=1 if md['default_visible'] else 0)
  # Copy the validated dense shoulder topology before introducing parents.
  for side in ['r','l']:
   src=np.array(A['upperarm_r']['source_positions']).reshape(-1,2)
   idx=np.array(A['upperarm_r']['indices']).reshape(-1,3)
   if side=='l':src[:,0]=1023-src[:,0];idx=idx[:,[0,2,1]]
   src += [DX,DY]
   await m.call(s,'set_mesh_topology',dict(document_uid=U,object_guid=objs['upperarm_'+side],positions=src.reshape(-1).tolist(),indices=idx.reshape(-1).tolist()))
   # Densify the torso side of the shared contour using material coordinates.
   n='cardigan_front_'+side;o=await obj(objs[n]);p=np.array(o['source_positions']).reshape(-1,2)
   mask=np.array(Image.open(O/'materials'/(n+'.png')))[:,:,3]>0;more=[]
   for y in range(352,591,6):
    for x in range(285,402,6):
     x=x if side=='r' else 1023-x
     if mask[y,x]:more.append([x+DX,y+DY])
   p=np.unique(np.round(np.vstack([p,more]),4),axis=0);tri=Delaunay(p).simplices
   await m.call(s,'set_mesh_topology',dict(document_uid=U,object_guid=objs[n],positions=p.reshape(-1).tolist(),indices=tri.reshape(-1).tolist()))
  body=await rot('Body_tilt',512,820);breath=await rot('Breath_upperbody',512,820,body)
  kd=await keys(body,'ParamBodyAngleX',[-10,0,10])
  for f in kd['forms']:await props(body,f,angle=f['keys'][0]['ParamBodyAngleX']*.6)
  kd=await keys(breath,'ParamBreath',[0,.5,1])
  for f in kd['forms']:await props(breath,f,scale=1+.004*f['keys'][0]['ParamBreath'])
  head=await rot('Head_small_turn',510,250,breath)
  kd=await keys(head,'ParamAngleX',[-30,0,30])
  for f in kd['forms']:
   v=f['keys'][0]['ParamAngleX'];await props(head,f,origin_x=DX+510+v*.1,angle=v*.025)
  heads=[n for n in material if n.startswith(('hair','face','ear','eye','iris','brow','nose','mouth','glasses'))]
  for n in heads:await parent(objs[n],head)
  for n in ['neck','shirt','cardigan_front_r','cardigan_front_l','cardigan_back','axilla_wedge_r','axilla_wedge_l']:await parent(objs[n],breath)
  for side in ['r','l']:
   S=side.upper();sgn=1 if side=='r' else -1
   mirror=lambda x:x if side=='r' else 1023-x
   front=await rot('Arm_front_'+S,mirror(365),505,breath)
   kd=await keys(front,'ExArmFront'+S,[0,15,30])
   for f in kd['forms']:
    v=f['keys'][0]['ExArmFront'+S];await props(front,f,scale=1-v*.004,angle=sgn*v*.35)
   shoulder=await rot('Shoulder_'+S,mirror(365),505,front)
   kd=await keys(shoulder,'ExArmRaise'+S,KEYS)
   for f in kd['forms']:await props(shoulder,f,angle=sgn*f['keys'][0]['ExArmRaise'+S]*5)
   elbow=await rot('Elbow_'+S,mirror(262),656,shoulder)
   kd=await keys(elbow,'ExElbow'+S,[0,7.5,15,22.5,30])
   for f in kd['forms']:await props(elbow,f,angle=-sgn*f['keys'][0]['ExElbow'+S]*(110/30))
   wrist=await rot('Wrist_'+S,mirror(204),852,elbow)
   await parent(objs['upperarm_'+side],shoulder);await parent(objs['forearm_'+side],elbow);await parent(objs['hand_'+side],wrist)
   kd=await keys(objs['upperarm_'+side],'ExArmRaise'+S,KEYS)
   for f in kd['forms']:
    v=f['keys'][0]['ExArmRaise'+S];source=next(t for t in A['upperarm_r']['forms'] if t['keys'][0]['ExArmRaiseR']==v)
    p=np.array(source['positions']).reshape(-1,2)
    if side=='l':p[:,0]*=-1
    await pos(objs['upperarm_'+side],f,p)
   # Adopt the torso-side key displacement field without merging the wedge.
   old=A['torso_edge_r'];oldsrc=np.array(old['source_positions']).reshape(-1,2);ref=np.array(old['forms'][0]['positions']).reshape(-1,2)
   for n in ['cardigan_front_'+side,'axilla_wedge_'+side]:
    g=objs[n];o=await obj(g);query=np.array(o['source_positions']).reshape(-1,2)-[DX,DY]
    if side=='l':query[:,0]=1023-query[:,0]
    kd=await keys(g,'ExArmRaise'+S,KEYS);baseline=next(f for f in kd['forms'] if f['keys'][0]['ExArmRaise'+S]==0)['positions'];baseline=np.array(baseline).reshape(-1,2)
    for f in kd['forms']:
     v=f['keys'][0]['ExArmRaise'+S];form=next(t for t in old['forms'] if t['keys'][0]['ExArmRaiseR']==v);delta=np.array(form['positions']).reshape(-1,2)-ref
     interp=LinearNDInterpolator(oldsrc,delta,fill_value=0);move=interp(query)
     if side=='l':move[:,0]*=-1
     await pos(g,f,baseline+move)
   # Frontal knees: modest auxiliary foreshortening, never a sideways swing.
   knee=await rot('Knee_aux_'+S,mirror(375),1005)
   kd=await keys(knee,'ExKnee'+S,[0,15,30])
   for f in kd['forms']:await props(knee,f,scale=1-.003*f['keys'][0]['ExKnee'+S])
   ankle=await rot('Ankle_'+S,mirror(365),1345,knee)
   kd=await keys(ankle,'ExAnkle'+S,[-15,0,15])
   for f in kd['forms']:await props(ankle,f,angle=sgn*f['keys'][0]['ExAnkle'+S]*.5)
   await parent(objs['shin_'+side],knee);await parent(objs['foot_'+side],ankle)
   print('RIG SIDE',S,flush=True)
  # Independent eye deformation and a separate authored closed eyelid.
  for side in ['r','l']:
   pid='ParamEye'+side.upper()+'Open'
   for kind in ['eye_white','iris','eyelid_upper','eyelid_lower','eyelid_closed']:
    g=objs[kind+'_'+side];kd=await keys(g,pid,[0,.15,.5,1]);ref=np.array(next(f for f in kd['forms'] if f['keys'][0][pid]==1)['positions']).reshape(-1,2)
    for f in kd['forms']:
     v=f['keys'][0][pid]
     if kind=='eyelid_closed':await props(g,f,opacity=max(0,1-v/.15))
     else:
      await props(g,f,opacity=min(1,v/.15));p=ref.copy();p[:,1]=p[:,1].mean()+(p[:,1]-p[:,1].mean())*max(.08,v);await pos(g,f,p)
  for n in ['mouth_upper','mouth_lower','mouth_inside']:
   g=objs[n];kd=await keys(g,'ParamMouthOpenY',[0,.25,.5,1]);ref=np.array(kd['forms'][0]['positions']).reshape(-1,2)
   for f in kd['forms']:
    v=f['keys'][0]['ParamMouthOpenY'];await props(g,f,opacity=min(1,v*4) if n=='mouth_inside' else 1-min(1,v*4))
    if n=='mouth_inside':
     p=ref.copy();p[:,1]=p[:,1].min()+(p[:,1]-p[:,1].min())*max(.1,v);await pos(g,f,p)
  (O/'rig.json').write_text(json.dumps(dict(objects={n:objs[n] for n in material},deformers=rig),indent=2))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_fullbody_step03_rig.cmo3')),flush=True)
  poses=[dict(name='neutral',parameters={}),dict(name='blink',parameters={'ParamEyeROpen':0,'ParamEyeLOpen':0}),dict(name='speak',parameters={'ParamMouthOpenY':1})]
  for side in ['R','L']:
   for v in KEYS:poses.append(dict(name=f'arm_{side}_{v}',parameters={'ExArmRaise'+side:v}))
  poses += [dict(name='both_up',parameters={'ExArmRaiseR':30,'ExArmRaiseL':30})]
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/rig-first',poses=poses,request_id='fullbody-r2-rig-first',width=896,height=896))),flush=True)
asyncio.run(main())
