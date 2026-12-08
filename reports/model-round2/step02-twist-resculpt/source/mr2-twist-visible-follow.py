exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 stage=sys.argv[1] if len(sys.argv)>1 else '2v';T=O/f'stage{stage}';I=read(O/'twist-resculpt/before-inventory.json');chosen=[o for o in I['objects'] if o['type']=='CArtMeshSource' and o.get('visible_in_hierarchy') and (any(k in o['name'].lower() for k in ['upper','fore','hand','shirt','cardigan','pelvis','thigh','shin','foot','face','neck','glasses']) and not any(k in o['name'] for k in ['eyelid','mouth']))];base=dict(ExExerciseActive=1,ExHandsLap=0,ExArmArtR=0,ExArmArtL=0);poses=[dict(name=str(q),parameters=dict(base,ExTorsoTwist=q)) for q in [0,-1,-.5,.5,1]];rows=[]
 async with m.client() as s:
  d=await raw(s,'evaluate',dict(document_uid=read(O/f'stage{stage}-state.json')['front'],object_guids=[o['guid'] for o in chosen],poses=poses,base_pose='default'));put(T/'visible-follow-evaluation.json',d);zero={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in d['poses'][0]['objects']}
  for p in d['poses']:
   for o in p['objects']:
    if o['opacity']<.99:continue
    delta=np.array(o['canvas_positions']).reshape(-1,2)-zero[o['guid']];rows.append(dict(pose=p['name'],name=next(z['name'] for z in chosen if z['guid']==o['guid']),guid=o['guid'],median_dx=float(np.median(delta[:,0])),median_dy=float(np.median(delta[:,1])),max_coordinate_delta=float(abs(delta).max())))
 put(T/'visible-part-follow.json',dict(units='native canvas pixels; only visible_in_hierarchy source meshes with evaluated opacity >=0.99; corresponding vertices; no hidden arm proxy substituted',rows=rows));print('VISIBLE PART FOLLOW',json.dumps([r for r in rows if r['pose']=='1']),flush=True)
asyncio.run(main())
