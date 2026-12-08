exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 stage=sys.argv[1] if len(sys.argv)>1 else '2v';T=O/f'stage{stage}';S=O/'twist-resculpt';u=read(O/f'stage{stage}-state.json')['front'];inv=read(S/'before-inventory.json');names=['pelvis','thigh_r','thigh_l','shin_r','shin_l','foot_r','foot_l','face','glasses','neck','shirt','cardigan_front_r','cardigan_front_l','upperarm_r','upperarm_l','forearm_r','forearm_l','hand_r','hand_l'];chosen=[o for o in inv['objects'] if o['name'] in names];base=dict(ExExerciseActive=1,ExHandsLap=0,ExArmArtR=0,ExArmArtL=0);poses=[dict(name=str(q),parameters=dict(base,ExTorsoTwist=q)) for q in [0,-1,-.5,.5,1]];rows=[]
 async with m.client() as s:
  ev=await raw(s,'evaluate',dict(document_uid=u,object_guids=[o['guid'] for o in chosen],poses=poses,base_pose='default'));before={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in ev['poses'][0]['objects']};put(T/'landmark-evaluation.json',ev)
  for pose in ev['poses']:
   for o in pose['objects']:
    a=np.array(o['canvas_positions']).reshape(-1,2);b=before[o['guid']];delta=a-b;rows.append(dict(pose=pose['name'],name=next(z['name'] for z in chosen if z['guid']==o['guid']),opacity=o['opacity'],median_delta_xy=np.median(delta,axis=0).tolist(),min_delta_xy=delta.min(0).tolist(),max_delta_xy=delta.max(0).tolist(),maximum_coordinate_delta=float(abs(delta).max()),vertex_count=len(a)))
  put(T/'part-follow-measurements.json',dict(units='Native canvas pixels; X positive screen-right, Y positive down. Median of actual corresponding mesh vertices, not planned control points. Hidden source meshes may have opacity 0; retained for structural audit.',rows=rows))
  # Independently export every pre-existing character material and compare pixel hashes.
  ref=read(O/'snapshots/after-chair-color-final/front/index.json')['objects'];out=[];folder=T/'texture-check';folder.mkdir(exist_ok=True)
  for r in ref:
   if 'texture_rgba_sha256' not in r:continue
   f=folder/(r['guid']+'.png')
   if not f.exists():await m.call(s,'export_mesh_texture',dict(document_uid=u,object_guid=r['guid'],path=str(f)))
   a=Image.open(f).convert('RGBA');h=hashlib.sha256(a.tobytes()).hexdigest();out.append(dict(name=r['name'],guid=r['guid'],expected=r['texture_rgba_sha256'],actual=h,equal=h==r['texture_rgba_sha256']))
  put(T/'texture-preservation.json',dict(materials_checked=len(out),changed=sum(not r['equal'] for r in out),rows=out));assert all(r['equal'] for r in out)
  g=read(O/'round2-rig.json')['MR2_TorsoTwist']['guid'];old=read(S/'r4-before-twist.json');now=await raw(s,'object',dict(document_uid=u,object_guid=g));put(T/'final-twist-object.json',now);zero=lambda d:next(f for f in d['forms'] if kv(f)['ExTorsoTwist']==0);assert digest(zero(old))==digest(zero(now));cloth='422a3352-75bf-4b5f-8dbb-d36ae22bda0b';cb=read(S/'r5-before-cardigan.json');ca=await raw(s,'object',dict(document_uid=u,object_guid=cloth));put(T/'final-cardigan-object.json',ca);checks=[]
  for f in cb['forms']:
   matches=[z for z in ca['forms'] if kv(z).get('ExTorsoTwist')==0 and {k:v for k,v in kv(z).items() if k!='ExTorsoTwist'}==kv(f)];assert len(matches)==1;z=matches[0];same=f['positions']==z['positions'];assert same;checks.append(dict(original_keys=kv(f),original_positions_sha256=digest(f['positions']),new_positions_sha256=digest(z['positions']),equal=same))
  current=await m.call(s,'objects',dict(document_uid=u));clean=lambda p:{k:v for k,v in p.items() if k!='current'};assert [clean(p) for p in inv['parameters']]==[clean(p) for p in current['parameters']]
  put(T/'zero-form-guard.json',dict(before=digest(zero(old)),after=digest(zero(now)),equal=True,edited_object_guids=[g,cloth],cardigan_original_neutral_forms=checks,existing_parameter_definitions_identical=True))
 print('PART AND MATERIAL PROOF',len(out),'unchanged',flush=True)
asyncio.run(main())
