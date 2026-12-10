exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 async with m.client() as s:
  edits=[]
  for side in ['r','l']:
   for pref,z in [('',410),('Ep01_polish_',411)]:
    n=pref+'cardigan_shoulder_patch_'+side;o=read(B/'before'/(n+'.json'));pid='ExArmRaise'+side.upper()
    for f in o['forms']:
     v=kv(f)
     if v.get(pid) in [26,30] and v.get('ExArmFront'+side.upper())==0 and v.get('ExExerciseActive')==0:
      await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],properties={'draw_order':z},compact=True));edits.append(dict(name=n,form=f['guid'],keys=v,old=f['draw_order'],new=z))
  put(B/'candidate-A-order.json',edits)
  ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-A',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-A'/(p['name']+'.png'))) for p in ps],B/'candidate-A-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step02_order_candidate.cmo3')))
  print('ORDER CANDIDATE',len(edits),flush=True)
asyncio.run(main())
