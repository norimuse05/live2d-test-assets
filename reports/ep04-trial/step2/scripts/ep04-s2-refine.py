exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 async with m.client() as s:
  ns=['cardigan_shoulder_patch_r','Ep01_polish_cardigan_shoulder_patch_r'];obs={n:read(B/'before'/(n+'.json')) for n in ns}
  ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=[o['guid'] for o in obs.values()],poses=[dict(name=f'v{v}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [26,30]],base_pose='default'));world={int(row['name'][1:]):{o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in row['objects']} for row in ev['poses']};edits=[]
  for n,o in obs.items():
   for f in o['forms']:
    v=kv(f);value=v.get('ExArmRaiseR')
    if value not in [26,30] or v.get('ExArmFrontR',0)!=0 or v.get('ExExerciseActive',0)!=0:continue
    local=np.array(f['positions']).reshape(-1,2);xy=world[int(value)][o['guid']];A=np.linalg.lstsq(np.c_[local,np.ones(len(local))],xy,rcond=None)[0];fit=float(abs(np.c_[local,np.ones(len(local))]@A-xy).max());assert fit<.01,(n,fit)
    w=np.exp(-((xy[:,0]-725)/45)**2-((xy[:,1]-535)/35)**2)*(.5 if value==26 else 1);delta=np.c_[-16*w,-16*w];new=local+delta@np.linalg.inv(A[:2,:]);await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],positions=new.reshape(-1).tolist(),compact=True));edits.append(dict(name=n,form=f['guid'],keys=v,max_canvas_shift_native=float(np.linalg.norm(delta,axis=1).max()),affine_fit_error=fit))
  put(B/'candidate-C-refinement.json',edits);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-C2',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-C2'/(p['name']+'.png'))) for p in ps],B/'candidate-C2-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step05_overlap_candidate.cmo3')));print('C2',len(edits),flush=True)
asyncio.run(main())
