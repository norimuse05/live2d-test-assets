import sys,json,asyncio,math,time
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
from PIL import Image
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig.json').read_text());A=json.loads((m.ROOT/'trial-a-v31-r2-results/final-geometry.json').read_text());KEYS=[0,15,22,26,30];DX,DY=384,128
def clip(poly,test):
 out=[]
 if not poly:return out
 a=poly[-1];va=test(a)
 for b in poly:
  vb=test(b)
  if (va>=0)!=(vb>=0):out.append(a+(b-a)*(va/(va-vb)))
  if vb>=0:out.append(b)
  a=b;va=vb
 return out
def trim(original,side):
 p=np.array(original['source_positions']).reshape(-1,2)-[DX,DY];idx=np.array(original['indices']).reshape(-1,3);pts=[];tris=[];lookup={}
 if side=='l':p[:,0]=1023-p[:,0]
 for tri in idx:
  # A shoulder patch covers the lower/outer region. Keep top and inner torso.
  poly=[p[i] for i in tri]
  regions=[clip(poly,lambda v:400-v[1]),clip(clip(poly,lambda v:v[1]-400),lambda v:v[0]-450)]
  for q in regions:
   ids=[]
   for v in q:
    key=tuple(np.round(v,5))
    if key not in lookup:lookup[key]=len(pts);pts.append(v)
    ids.append(lookup[key])
   for j in range(1,len(ids)-1):
    a,b,c=[pts[i] for i in [ids[0],ids[j],ids[j+1]]];area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(area)>.0001:tris.extend([ids[0],ids[j],ids[j+1]])
 p=np.array(pts)
 if side=='l':p[:,0]=1023-p[:,0]
 return p+[DX,DY],tris
async def main():
 async with m.client() as s:
  async def ob(g):return await m.call(s,'object',dict(document_uid=U,object_guid=g))
  async def top(g,p,idx):await m.call(s,'set_mesh_topology',dict(document_uid=U,object_guid=g,positions=np.array(p).reshape(-1).tolist(),indices=np.array(idx).reshape(-1).tolist()))
  async def bind(g,n,source):
   old=await ob(g);source=np.vstack([source,np.array(old['source_positions']).reshape(-1,2)])
   tx=await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=g,path=f'{OUT}/evidence/texture-before-{n}-{time.time_ns()}.png'))
   im=Image.open(O/'materials'/(n+'.png')).convert('RGBA');bb=im.getbbox();samples=np.array(source)-[DX,DY];low=np.minimum(samples.min(axis=0),bb[:2])-20;high=np.maximum(samples.max(axis=0),bb[2:])+20;box=(max(0,int(low[0])),max(0,int(low[1])),min(1024,int(high[0])+1),min(1536,int(high[1])+1));fn=n+'-support-'+str(time.time_ns())+'.png';im.crop(box).save(O/'materials'/fn)
   tr=tx['image_to_source'];await m.call(s,'replace_mesh_texture_resized',dict(document_uid=U,object_guid=g,path=OUT+'/materials/'+fn,origin_offset=[box[0]+DX-tr[2],box[1]+DY-tr[5]]))
  # Left silhouette differs from the right. Use its complete own material,
  # retaining the adopted deformation field rather than clipping it to R alpha.
  g=rig['objects']['upperarm_l'];im=Image.open(O/'materials/upperarm_l.png');bb=im.getbbox();p=[]
  for y in np.linspace(bb[1]-8,bb[3]+8,48):
   for x in np.linspace(bb[0]-8,bb[2]+8,27):p.append([x+DX,y+DY])
  p=np.array(p);tri=Delaunay(p).simplices;await bind(g,'upperarm_l',p);await top(g,p,tri)
  kd=await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=g,parameter_id='ExArmRaiseL',values=KEYS));src=np.array(A['upperarm_r']['source_positions']).reshape(-1,2);ref=np.array(A['upperarm_r']['forms'][0]['positions']).reshape(-1,2);q=p-[DX,DY];q[:,0]=1023-q[:,0]
  for f in kd['forms']:
   v=f['keys'][0]['ExArmRaiseL'];old=next(t for t in A['upperarm_r']['forms'] if t['keys'][0]['ExArmRaiseR']==v);move=LinearNDInterpolator(src,np.array(old['positions']).reshape(-1,2)-ref,fill_value=0)(q);move[:,0]*=-1;dest=p-[1042,633]+move
   await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=dest.reshape(-1).tolist(),compact=True))
  for side in ['r','l']:
   n='cardigan_front_'+side;g=rig['objects'][n];original=await ob(g);newname='cardigan_shoulder_patch_'+side
   before={o['guid'] for o in (await m.call(s,'objects',dict(document_uid=U)))['objects']}
   await m.call(s,'duplicate_objects',dict(document_uid=U,object_guids=[g]));after=(await m.call(s,'objects',dict(document_uid=U)))['objects'];clone=next(o['guid'] for o in after if o['guid'] not in before)
   await m.call(s,'rename_object',dict(document_uid=U,object_guid=clone,name=newname));rig['objects'][newname]=clone
   # This is the SAME cardigan material split into two meshes, not new paint.
   p=np.array(A['torso_edge_r']['source_positions']).reshape(-1,2);idx=np.array(A['torso_edge_r']['indices']).reshape(-1,3)
   if side=='l':p[:,0]=1023-p[:,0];idx=idx[:,[0,2,1]]
   p += [DX,DY]
   for target,mat in [(clone,n),(rig['objects']['axilla_wedge_'+side],'axilla_wedge_'+side)]:
    await bind(target,mat,p);await top(target,p,idx)
    kd=await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=target,parameter_id='ExArmRaise'+side.upper(),values=KEYS))
    for f in kd['forms']:
     v=f['keys'][0]['ExArmRaise'+side.upper()];old=next(t for t in A['torso_edge_r']['forms'] if t['keys'][0]['ExArmRaiseR']==v);dest=np.array(old['positions']).reshape(-1,2)+[272,478]
     if side=='l':dest[:,0]=1023-dest[:,0]
     # Current parent is Breath rotation at master512,820.
     dest-= [512,820]
     await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=target,form_guid=f['guid'],positions=dest.reshape(-1).tolist(),compact=True))
   keep,idx=trim(original,side);await top(g,keep,idx)
   print('SHOULDER PATCH',side,flush=True)
  (O/'rig.json').write_text(json.dumps(rig,indent=2))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_fullbody_step04_shoulder_fix.cmo3')),flush=True)
  poses=[dict(name='neutral',parameters={}),dict(name='both_up',parameters={'ExArmRaiseR':30,'ExArmRaiseL':30})]
  for side in ['R','L']:
   for v in KEYS:poses.append(dict(name=f'arm_{side}_{v}',parameters={'ExArmRaise'+side:v}))
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/shoulder-fix',poses=poses,request_id='fullbody-r2-shoulder-fix',width=896,height=896))),flush=True)
asyncio.run(main())
