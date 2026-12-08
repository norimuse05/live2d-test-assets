exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 T=O/'final-instructions/R7-work';u=read(T/'state.json')['front'];out=T/'motions';out.mkdir(exist_ok=True);index=[]
 async with m.client() as s:
  for kind,src in [('body','body-timeline.json'),('face','face-timeline.json')]:
   rows=read(T/src);poses={p['name']:p['parameters'] for p in read(T/'demo-poses.json')};state=out/f'{kind}-scene-state.json'
   scene=read(state) if state.exists() else await m.call(s,'create_animation_scene',dict(model_document_uid=u,name='Twist_resculpt_'+kind,fps=30,duration_frames=361));put(state,scene);aid=scene['document_uid'];tr=scene['model_track_guid'];tracks={p:[dict(frame=r['frame'],value=round(poses[r['pose']][p],3),interpolation='linear') for r in rows] for p in poses[rows[0]['pose']]}
   await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=tr,parameter_id=p,keys=keys) for p,keys in tracks.items()]));samples={};error=0;source_error=0
   for pid in ['ExTorsoTwist','ParamAngleX','ExTwistFaceDetail','ParamEyeBallX']:
    data=await m.call(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=tr,parameter_id=pid,frames=list(range(361))));samples[pid]=data
    error=max(error,max(abs(r['value']-tracks[pid][r['frame']]['value']) for r in data['samples']))
    source_error=max(source_error,max(abs(r['value']-poses[rows[r['frame']]['pose']][pid]) for r in data['samples']))
   assert error<2e-5,error
   assert source_error<.00051,source_error
   dest=out/f'twist-{kind}-12sec.can3';await m.call(s,'save_as_new',dict(document_uid=aid,path=str(dest)));motion=out/f'twist-{kind}-12sec.motion3.json';await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=tr,path=str(motion)));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(out/f'{kind}-native-samples.json',samples);index.append(dict(kind=kind,maximum_parameter_error=error,maximum_error_vs_unquantized_render_curve=source_error,native_key_decimals=3,frames_sampled=361,fps=30,duration=12,can3=dest.name,can3_sha256=sha(dest),motion3=motion.name,motion3_sha256=sha(motion)));print('CAN3 VERIFIED',kind,error,'render_curve_error',source_error,flush=True)
 put(out/'verification.json',dict(model=read(T/'model.json'),head_timing='head 3 frames ahead of trunk; body delayed 0.1s, face-led interpretation; angle range unchanged',scenes=index))
asyncio.run(main())
