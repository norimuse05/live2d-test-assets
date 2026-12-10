exec(open('tmp/ep04-common.py',encoding='utf-8').read())
B=Path(r'C:\live2d-test\ep02-motion');OUT=REPO/'reports/ep02-motion'
async def main():
 B.mkdir(exist_ok=True)
 async with m.client() as s:
  await raw(s,'open_project',dict(path=str(SOURCE),wait_seconds=20));st=await raw(s,'status',dict(lightweight=True));u=st['current_document_uid'];put(B/'state.json',dict(document_uid=u,source=str(SOURCE),source_sha256=sha(SOURCE),editor=st))
  await m.call(s,'save_as_new',dict(document_uid=u,path=str(B/'secchan_ep02_step01_R7_copy.cmo3')))
  inv=await raw(s,'objects',dict(document_uid=u));put(B/'inventory.json',inv)
  top={}
  for o in inv['objects']:
   if o['type']!='CArtMeshSource' or not o.get('visible_in_hierarchy'):continue
   x=await raw(s,'object',dict(document_uid=u,object_guid=o['guid'],geometry=True,form_guids=[]));top[o['guid']]=dict(x,visible=o['visible'])
  put(B/'audit-input/audit/front-mesh-topology.json',top);put(B/'audit-input/audit/front-geometry-equivalence.json',dict(groups=[dict(canonical=g) for g in top]))
  relevant=[]
  for o in inv['objects']:
   if o['type']=='CArtMeshSource':continue
   if any(w in o['name'].lower() for w in ['head','neck','shrug','circle']):
    x=await raw(s,'object',dict(document_uid=u,object_guid=o['guid']));put(B/'rig-reference'/(o['guid']+'.json'),x);relevant.append(dict(guid=o['guid'],name=o['name'],parameter_ids=sorted({k for f in x.get('forms',[]) for d in f.get('keys',[]) for k in d})))
  put(B/'relevant-rig.json',relevant)
  base=dict(read(Path(r'C:\live2d-test\ep01-v3-retiming\motions\02_neck-poses.json'))[0]['parameters']);base['ParamAngleZ']=0
  ps=[dict(name='right',parameters=dict(base,ParamAngleX=-24)),dict(name='right_mid',parameters=dict(base,ParamAngleX=-12)),dict(name='front',parameters=base),dict(name='left_mid',parameters=dict(base,ParamAngleX=12)),dict(name='left',parameters=dict(base,ParamAngleX=24))]
  await render(s,u,B/'neck-turn/static',ps,1024);await m.call(s,'release_renderers',dict(document_uid=u));put(B/'neck-turn/static-poses.json',ps)
 font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',18);contact=Image.new('RGB',(5*350,450),'#F7F3E9');d=ImageDraw.Draw(contact)
 for i,p in enumerate(ps):
  im=Image.open(B/'neck-turn/static'/(p['name']+'.png')).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT);out=full(im);out.save(B/'neck-turn'/('mirror-'+p['name']+'.png'));contact.paste(out.crop((790,120,1140,530)),(i*350,0));d.text((i*350+5,415),p['name']+' X='+str(p['parameters']['ParamAngleX']),font=font,fill='#203020')
 contact.save(B/'neck-turn/static-contact.png')
 print('STATIC READY',u,'RIG',relevant,flush=True)
asyncio.run(main())
