exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 async with m.client() as s:
  edits=[]
  for n in ['upperarm_r','Ep01_polish_upperarm_r','cardigan_shoulder_patch_r','Ep01_polish_cardigan_shoulder_patch_r']:
   o=read(B/'before'/(n+'.json'))
   for f in o['forms']:
    v=kv(f)
    if v.get('ExArmRaiseR') not in [26,30] or v.get('ExArmFrontR',0)!=0 or v.get('ExExerciseActive',0)!=0:continue
    await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],positions=f['positions'],compact=True));edits.append(dict(name=n,form=f['guid'],action='restored original shape'))
  put(B/'candidate-C3-restores.json',edits);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-C3',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-C3'/(p['name']+'.png'))) for p in ps],B/'candidate-C3-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step06_torso_tuck_candidate.cmo3')));print('C3',len(edits),flush=True)
asyncio.run(main())
