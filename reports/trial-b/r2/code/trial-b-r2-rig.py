import asyncio,json,sys,math
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r2-results';OUT='trial-b-r2-results';U=json.loads((O/'state.json').read_text())['uid'];PAD=384
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
async def main():
 async with m.client() as s:
  objs={o['name']:o for o in (await m.call(s,'objects',dict(document_uid=U)))['objects']}
  rot=await m.call(s,'create_rotation',dict(document_uid=U,name='Knee_R_arc',x=286+PAD,y=930))
  for n in ['shin_r','foot_r']:await m.call(s,'reparent',dict(document_uid=U,object_guid=objs[n]['guid'],parent_guid=rot['guid']))
  await m.call(s,'create_parameter',dict(document_uid=U,id='ExKneeR',name='右膝伸展',minimum=0,maximum=30,default_value=0))
  o=await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=rot['guid'],parameter_id='ExKneeR',values=[0,7.5,15,22.5,30]))
  for f in o['forms']:
   value=f['keys'][0]['ExKneeR'];await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=rot['guid'],form_guid=f['guid'],properties={'angle':value*3},compact=True))
  modifications=[]
  for n in ['thigh_r','shin_r']:
   obj=await m.call(s,'object',dict(document_uid=U,object_guid=objs[n]['guid']));source=obj['forms'][0]['positions']
   keyed=await m.call(s,'add_parameter_keys',dict(document_uid=U,object_guid=obj['guid'],parameter_id='ExKneeR',values=[0,15,30]))
   for f in keyed['forms']:
    v=f['keys'][0]['ExKneeR'];t=v/30;positions=[];maxdist=0
    for i in range(0,len(source),2):
     x,y=source[i:i+2]
     if n=='thigh_r':
      weight=(1-smooth((x-PAD-215)/170))*smooth((y-900)/105)
      nx=x+18*t*weight;ny=y-30*t*weight
     else:
      weight=1-smooth((y+10)/150)
      nx=x*(1-.10*t*weight);ny=y+10*t*weight
     maxdist=max(maxdist,math.hypot(nx-x,ny-y));positions.extend([nx,ny])
    await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=obj['guid'],form_guid=f['guid'],positions=positions,compact=True))
    modifications.append(dict(mesh=n,value=v,max_vertex_displacement_px=round(maxdist,3),purpose='drawn-pose silhouette/fold shaping, not hole repair'))
  for n,order in [('thigh_r',430),('shin_r',420),('foot_r',410),('static_body',400)]:
   obj=await m.call(s,'object',dict(document_uid=U,object_guid=objs[n]['guid']))
   for f in obj['forms']:await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=obj['guid'],form_guid=f['guid'],properties={'draw_order':order},compact=True))
  (O/'rig.json').write_text(json.dumps(dict(uid=U,knee=rot['guid'],objects={n:o['guid'] for n,o in objs.items()},pivot_master=[286,930],pivot_canvas=[670,930],modifications=modifications),indent=2))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r2_step03_pose_shapes.cmo3')),flush=True)
  geometry={}
  for n in ['thigh_r','shin_r','foot_r']:geometry[n]=await m.call(s,'object',dict(document_uid=U,object_guid=objs[n]['guid']))
  (O/'geometry-posed.json').write_text(json.dumps(geometry))
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/poses-r2',poses=[dict(name='knee_'+str(v).replace('.','_'),parameters={'ExKneeR':v}) for v in [0,7.5,15,22.5,30]],request_id='trialb-r2-poses2',width=1536,height=1536))),flush=True)
asyncio.run(main())
