exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 B.mkdir(exist_ok=True);inv=read(FIRST/'inventory.json');D={o['name']:o for o in inv['objects']}
 targets=[n for n,o in D.items() if o['type']=='CArtMeshSource' and any(k in n for k in ['upperarm','axilla_wedge','shoulder_patch']) and not n.startswith(('Ep01_arm_','EP01_selected_'))]
 peak=read(FIRST/'motions/stretch-poses.json')[120]['parameters'];peak.pop('ExTrialAnkleCircleR',None)
 async with m.client() as s:
  images=[('baseline',Image.open(FIRST/'probe/stretch_30.png'))];put(B/'peak.json',peak)
  for n in targets:
   o=await raw(s,'object',dict(document_uid=U,object_guid=D[n]['guid']));put(B/'before'/(n+'.json'),o)
  ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=[D[n]['guid'] for n in targets],poses=[dict(name='peak',parameters=peak)],base_pose='default'));put(B/'peak-targets.json',ev)
  for n in targets:
   o=D[n]
   if not o['visible'] or not o['visible_in_hierarchy']:continue
   g=o['guid'];await m.call(s,'set_visibility',dict(document_uid=U,object_guid=g,visible=False))
   try:
    dest=B/'ablation'/n;await render(s,U,dest,[dict(name='peak',parameters=peak)],1024);await m.call(s,'release_renderers',dict(document_uid=U));images.append(('without '+n,Image.open(dest/'peak.png')))
   finally:await m.call(s,'set_visibility',dict(document_uid=U,object_guid=g,visible=True))
   print('ABLATION',n,flush=True)
  sheet2(images,B/'ablation-contact.png');put(B/'targets.json',targets)
  for n in targets:
   o=read(B/'before'/(n+'.json'));print('TARGET',n,'visible',D[n]['visible'],'grids',[(p,sorted({kv(f).get(p) for f in o['forms']})) for p in {k for f in o['forms'] for k in kv(f)}],flush=True)
asyncio.run(main())
