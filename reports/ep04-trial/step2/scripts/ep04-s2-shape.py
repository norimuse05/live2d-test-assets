exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 async with m.client() as s:
  # Reject candidate A: the original chest/sleeve creases become exposed when the whole patch is put behind the arm.
  for e in read(B/'candidate-A-order.json'):await m.call(s,'set_form_properties',dict(document_uid=U,object_guid=read(B/'before'/(e['name']+'.json'))['guid'],form_guid=e['form'],properties={'draw_order':e['old']},compact=True))
  ns=[p+'_'+side for side in ['r','l'] for p in ['upperarm','Ep01_polish_upperarm','cardigan_shoulder_patch','Ep01_polish_cardigan_shoulder_patch']]+['upperarm_l_inner_base'];obs={n:read(B/'before'/(n+'.json')) for n in ns};gs=[o['guid'] for o in obs.values()]
  ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=gs,poses=[dict(name=f'v{v}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [26,30]],base_pose='default'));world={int(row['name'][1:]):{o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in row['objects']} for row in ev['poses']};edits=[]
  for n,o in obs.items():
   side='l' if '_l' in n else 'r';pid='ExArmRaise'+side.upper()
   for f in o['forms']:
    v=kv(f);value=v.get(pid)
    if value not in [26,30] or v.get('ExArmFront'+side.upper())!=0 or v.get('ExExerciseActive')!=0:continue
    local=np.array(f['positions']).reshape(-1,2);xy=world[int(value)][o['guid']];A=np.linalg.lstsq(np.c_[local,np.ones(len(local))],xy,rcond=None)[0];fit=float(abs(np.c_[local,np.ones(len(local))]@A-xy).max());assert fit<.01,fit
    center=np.array([716,522] if side=='r' else [1080,522]);w=np.exp(-((xy[:,0]-center[0])/26)**2-((xy[:,1]-center[1])/22)**2);amp=(18 if side=='r' else 14)*(.5 if value==26 else 1);delta=np.c_[amp*w,np.zeros(len(w))];new=local+delta@np.linalg.inv(A[:2,:]);await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=o['guid'],form_guid=f['guid'],positions=new.reshape(-1).tolist(),compact=True));edits.append(dict(name=n,form=f['guid'],keys=v,max_canvas_shift_native=float(np.linalg.norm(delta,axis=1).max()),affine_fit_error=fit))
  put(B/'candidate-B-shape.json',edits);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-B',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-B'/(p['name']+'.png'))) for p in ps],B/'candidate-B-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step03_shape_candidate.cmo3')));print('SHAPE CANDIDATE',len(edits),flush=True)
asyncio.run(main())
