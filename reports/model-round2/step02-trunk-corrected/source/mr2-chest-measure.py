exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 T=O/'stage2c';u=read(O/'stage2c-state.json')['front'];inv=awaitable=None
 async with m.client() as s:
  inv=await m.call(s,'objects',dict(document_uid=u));names=['shirt','Ep01_polish_cardigan_front_r','Ep01_polish_cardigan_front_l'];sel=[o for o in inv['objects'] if o['name'] in names];g=next(o['guid'] for o in sel if o['name']=='shirt');base={'ExExerciseActive':1,'ExHandsLap':1,'ExArmArtR':4,'ExArmArtL':4};d=await raw(s,'evaluate',dict(document_uid=u,object_guids=[o['guid'] for o in sel],poses=[dict(name='neutral',parameters=base),dict(name='twist_minus',parameters=dict(base,ExTorsoTwist=-1)),dict(name='twist_plus',parameters=dict(base,ExTorsoTwist=1))],base_pose='default'))
 src={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in d['poses'][0]['objects']};p=src[g];targets=np.array([[820,680],[896,680],[970,680]]);indices=[int(np.argmin(np.sum((p-t)**2,axis=1))) for t in targets];out=[]
 for pose in d['poses']:
  points=next(np.array(o['canvas_positions']).reshape(-1,2) for o in pose['objects'] if o['guid']==g);trip=points[indices];fit=np.linalg.lstsq(np.c_[p,np.ones(len(p))],points,rcond=None)[0];res=points-np.c_[p,np.ones(len(p))]@fit;out.append(dict(pose=pose['name'],actual_shirt_vertex_indices=indices,actual_vertex_points=trip.tolist(),left_half_span=float(trip[1,0]-trip[0,0]),right_half_span=float(trip[2,0]-trip[1,0]),non_affine_RMS_px=float(np.sqrt(np.mean(res**2))),non_affine_max_px=float(np.max(abs(res)))))
 put(T/'chest-asymmetry-measured.json',dict(method='Actual Native shirt mesh canvas vertices, not planned warp control points. Same three nearest vertices to [820,680],[896,680],[970,680] tracked in all poses. Non-affine residual tests against the best single affine map of the actual neutral shirt mesh.',poses=out));print(json.dumps(out),flush=True)
asyncio.run(main())
