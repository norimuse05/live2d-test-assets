exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 T=O/'twist-resculpt';u=read(O/'stage2u-state.json')['front'];g='422a3352-75bf-4b5f-8dbb-d36ae22bda0b'
 async with m.client() as s:
  before=await raw(s,'object',dict(document_uid=u,object_guid=g));put(T/'r5-before-cardigan.json',before);await m.call(s,'add_parameter_keys',dict(document_uid=u,object_guid=g,parameter_id='ExTorsoTwist',values=[-1,-.5,0,.5,1]));obj=await raw(s,'object',dict(document_uid=u,object_guid=g));edits=[]
  for f in obj['forms']:
   q=kv(f)['ExTorsoTwist']
   if q!=1:continue
   p=np.array(f['positions']);p[22*2]+=.0015;await m.call(s,'set_form_positions',dict(document_uid=u,object_guid=g,form_guid=f['guid'],positions=p.tolist(),compact=True));edits.append(dict(form_guid=f['guid'],keys=kv(f),vertex_index=22,local_delta_xy=[.0015,0]))
  put(T/'r5-local-polish.json',dict(object_guid=g,name='cardigan_front_l',reason='Triangle 24 almost collinear at +1; moves its middle boundary vertex slightly outward without touching UV/material pixels.',edits=edits));put(T/'r5-after-cardigan.json',await raw(s,'object',dict(document_uid=u,object_guid=g)))
  path=T/'secchan_twist_resculpt_r5.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));put(T/'r5-model.json',dict(path=str(path),sha256=sha(path)));put(T/'state.json',read(O/'stage2u-state.json'));print('LOCAL POLISH SAVED',len(edits),flush=True)
  poses=[dict(name=f'key_{q}_{face}'.replace('-','m').replace('.','_'),parameters=dict(ExExerciseActive=1,ExHandsLap=0,ExArmArtR=0,ExArmArtL=0,ExTorsoTwist=q,ParamAngleX=30*q if face else 0)) for q in [-1,-.5,0,.5,1] for face in [0,1]];await render(s,u,O/'renders/twist-resculpt-r5-keys',poses)
asyncio.run(main())
