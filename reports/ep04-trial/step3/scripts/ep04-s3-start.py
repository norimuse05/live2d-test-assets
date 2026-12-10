exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
async def main():
 B.mkdir(exist_ok=True);D={o['name']:o for o in read(FIRST/'inventory.json')['objects']};ns=[p+'_'+side for side in ['r','l'] for p in ['upperarm','Ep01_polish_upperarm','cardigan_shoulder_patch','Ep01_polish_cardigan_shoulder_patch','axilla_wedge','Ep01_polish_axilla_wedge','cardigan_front','Ep01_polish_cardigan_front']]+['upperarm_l_inner_base']
 async with m.client() as s:
  status=await raw(s,'status',dict(lightweight=True));put(B/'editor.json',status);print('STATUS',str(status)[:2200],flush=True)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step01_step2_copy.cmo3')))
  for n in ns:put(B/'before'/(n+'.json'),await raw(s,'object',dict(document_uid=U,object_guid=D[n]['guid'])))
  ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=[D[n]['guid'] for n in ns],poses=[dict(name=f'v{v}',parameters=dict(read(STEP2/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [22,26,30]],base_pose='default'));put(B/'baseline-probe-geometry.json',ev)
  await render(s,U,B/'baseline',[dict(name='peak',parameters=read(STEP2/'peak.json'))],1024);await m.call(s,'release_renderers',dict(document_uid=U))
  print('STARTED',len(ns),flush=True)
asyncio.run(main())
