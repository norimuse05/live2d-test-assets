exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 async with m.client() as s:
  for e in read(B/'candidate-B-shape.json'):
   o=read(B/'before'/(e['name']+'.json'));f=next(f for f in o['forms'] if f['guid']==e['form']);await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],positions=f['positions'],compact=True))
  ns=[p+'_r' for p in ['cardigan_front','Ep01_polish_cardigan_front','upperarm','Ep01_polish_upperarm']]+[p+'_l' for p in ['cardigan_front','Ep01_polish_cardigan_front','cardigan_shoulder_patch','Ep01_polish_cardigan_shoulder_patch','upperarm','Ep01_polish_upperarm']]+['upperarm_l_inner_base'];obs={n:read(B/'before'/(n+'.json')) for n in ns}
  ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=[o['guid'] for o in obs.values()],poses=[dict(name=f'v{v}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [26,30]],base_pose='default'));world={int(row['name'][1:]):{o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in row['objects']} for row in ev['poses']};edits=[]
  for n,o in obs.items():
   side='l' if '_l' in n else 'r';pid='ExArmRaise'+side.upper()
   for f in o['forms']:
    v=kv(f);value=v.get(pid)
    if value not in [26,30] or v.get('ExArmFront'+side.upper(),0)!=0 or v.get('ExExerciseActive',0)!=0 or v.get('ExTorsoTwist',0)!=0:continue
    local=np.array(f['positions']).reshape(-1,2);xy=world[int(value)][o['guid']];A=np.linalg.lstsq(np.c_[local,np.ones(len(local))],xy,rcond=None)[0];fit=float(abs(np.c_[local,np.ones(len(local))]@A-xy).max());assert fit<.01,(n,fit)
    strength=.5 if value==26 else 1
    if side=='r':dx=24*np.exp(-((xy[:,0]-713)/32)**2-((xy[:,1]-523)/30)**2)
    else:
     x=xy[:,0];dx=np.where(x<1050,30*np.clip((x-1000)/50,0,1),np.where(x<1090,.75*(1090-x),0))*np.exp(-((xy[:,1]-523)/28)**2)
    delta=np.c_[dx*strength,np.zeros(len(xy))];new=local+delta@np.linalg.inv(A[:2,:]);await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],positions=new.reshape(-1).tolist(),compact=True));edits.append(dict(name=n,form=f['guid'],keys=v,max_canvas_shift_native=float(np.linalg.norm(delta,axis=1).max()),affine_fit_error=fit))
  put(B/'candidate-C-tuck.json',edits);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-C',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-C'/(p['name']+'.png'))) for p in ps],B/'candidate-C-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step04_tuck_candidate.cmo3')));print('TUCK CANDIDATE',len(edits),flush=True)
asyncio.run(main())
