import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r3-results';OUT='trial-b-r3-results';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig.json').read_text())
async def main():
 async with m.client() as s:
  g=rig['objects']['leg_r'];new=json.loads((O/'rig-art-progress.json').read_text()) if (O/'rig-art-progress.json').exists() else {}
  existing=(await m.call(s,'objects',dict(document_uid=U)))['objects']
  extra=[x['guid'] for x in existing if x['type']=='CArtMeshSource' and x['guid'] not in rig['objects'].values() and x['guid'] not in new.values()]
  if 'mid' not in new and len(extra)==1:new['mid']=extra[0]
  for n in ['mid','extended']:
   if n not in new:
    before={x['guid'] for x in (await m.call(s,'objects',dict(document_uid=U)))['objects']}
    dup=await m.call(s,'duplicate_objects',dict(document_uid=U,object_guids=[g]))
    after=(await m.call(s,'objects',dict(document_uid=U)))['objects'];ids=[x['guid'] for x in after if x['guid'] not in before and x['type']=='CArtMeshSource'];assert len(ids)==1,dup
    new[n]=ids[0]
   print('DRAWING',n,new[n],flush=True)
   (O/'rig-art-progress.json').write_text(json.dumps(new))
   print(await m.call(s,'replace_mesh_texture_resized',dict(document_uid=U,object_guid=new[n],path=OUT+'/materials/leg_r_'+n+'.png',origin_offset=[-110,-820])),flush=True)
   (O/'rig-art-progress.json').write_text(json.dumps(new))
  for name,guid,order in [('base',g,430),('mid',new['mid'],431),('extended',new['extended'],432)]:
   obj=await m.call(s,'object',dict(document_uid=U,object_guid=guid))
   for f in obj['forms']:
    v=f['keys'][0]['ExKneeR'];opacity=1 if name=='base' else min(1,v/15) if name=='mid' else max(0,(v-15)/15)
    await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=guid,form_guid=f['guid'],properties={'opacity':opacity,'draw_order':order},compact=True))
  print(await m.call(s,'replace_mesh_texture',dict(document_uid=U,object_guid=rig['objects']['static_body'],path=OUT+'/materials/static_body_clean_material.png')),flush=True)
  obj=await m.call(s,'object',dict(document_uid=U,object_guid=rig['objects']['static_body']))
  await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=obj['guid'],form_guid=obj['forms'][0]['guid'],properties={'draw_order':400},compact=True))
  rig['drawings']=dict(base=g,**new);(O/'rig-art.json').write_text(json.dumps(rig,indent=2))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_trialB_r3_step04_drawn_poses.cmo3')),flush=True)
  print(await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=OUT+'/renders/drawn',poses=[dict(name='knee_'+str(v),parameters={'ExKneeR':v}) for v in [0,5,10,15,20,25,30]],request_id='trialb-r3-drawn',width=1536,height=1536))),flush=True)
asyncio.run(main())
