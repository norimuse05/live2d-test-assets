exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
async def main():
 planned=read(B/'poses.json');assert planned[269]['parameters']==planned[270]['parameters'];frames=planned[:270]
 async with m.client() as s:
  scene=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep04_step4_shoulder40_9sec',fps=30,duration_frames=270));aid=scene['document_uid'];track=scene['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL'}
  edits=[dict(track_guid=track,parameter_id=k,keys=[dict(frame=i,value=r['parameters'][k],interpolation='step' if k in step else 'linear') for i,r in enumerate(frames)]) for k in frames[0]['parameters']];await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=edits));await m.call(s,'edit_animation_scene',dict(document_uid=aid,patch=dict(duration_frames=270,loop=False,fade_in_seconds=0,fade_out_seconds=0)));await m.call(s,'edit_animation_tracks',dict(document_uid=aid,action='update',track_guid=track,duration_frames=270,start_frame=0,internal_offset=0));err=0
  for k in frames[0]['parameters']:
   got=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id=k,frames=list(range(270))))
   for row in got['samples']:err=max(err,abs(row['value']-frames[row['frame']]['parameters'][k]))
  await m.call(s,'save_as_new',dict(document_uid=aid,path=str(B/'motions/shoulder40-9s.can3')));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=str(B/'motions/shoulder40-9s.motion3.json')));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));meta=read(B/'motions/shoulder40-9s.motion3.json')['Meta'];assert abs(meta['Duration']-9)<.001,meta;assert err<1e-9,err
  put(B/'animation-duration-verification.json',dict(meta=meta,video_frames=270,frame_index_range=[0,269],logical_endpoint_270_equals_frame269=True,native_readback_max_error=err));print('NATIVE 9SEC',meta,flush=True)
asyncio.run(main())
