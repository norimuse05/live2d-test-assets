exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
async def main():
 edits=[]
 async with m.client() as s:
  for side in ['r','l']:
   for prefix in ['upperarm','Ep01_polish_upperarm']:
    n=prefix+'_'+side;o=read(B/'before'/(n+'.json'));pid='ExArmRaise'+side.upper()
    for f in o['forms']:
     v=kv(f)
     if v.get(pid) not in [26,30] or v.get('ExArmFront'+side.upper(),0)!=0 or v.get('ExExerciseActive',0)!=0:continue
     z=551 if prefix.startswith('Ep01') else 550;await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],properties={'draw_order':z},compact=True));edits.append(dict(name=n,form=f['guid'],keys=v,old=f.get('draw_order'),new=z))
  put(B/'candidate-A-order.json',edits);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(STEP2/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [22,23,24,25,26,28,30]]
  await render(s,U,B/'candidate-A',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-A'/(p['name']+'.png'))) for p in ps],B/'candidate-A-contact.png',4)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step02_arm_front_candidate.cmo3')));print('ORDER',edits,flush=True)
asyncio.run(main())
