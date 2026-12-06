import sys,json,asyncio,shutil,hashlib
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r3-results';OUT='trial-b-r3-results';a=json.loads((O/'animation-state.json').read_text())
async def main():
 async with m.client() as s:
  print(await m.call(s,'edit_animation_tracks',dict(document_uid=a['uid'],action='update',track_guid=a['track'],start_frame=0,duration_frames=150,internal_offset=0)),flush=True)
  print(await m.call(s,'save_as_new',dict(document_uid=a['uid'],path=OUT+'/motions/secchan_trialB_r3_5sec_validated.can3')),flush=True)
  print(await m.call(s,'export_motion3',dict(document_uid=a['uid'],track_guid=a['track'],path=OUT+'/motions/secchan_trialB_r3_5sec.motion3.json')),flush=True)
if '--files-only' not in sys.argv:asyncio.run(main())
motion=json.loads((O/'motions/secchan_trialB_r3_5sec.motion3.json').read_text());native_duration=motion['Meta']['Duration']
segments=motion['Curves'][0]['Segments']
assert len(segments)==14 and segments[-5:-3]==[5,0] and segments[-3:]==[0,5.033,0],segments
# Remove only the exporter's redundant 33ms terminal hold. The specified four
# exercise keys at 0/2/3/5 seconds are kept exactly; no motion values are changed.
motion['Curves'][0]['Segments']=segments[:-3];motion['Meta'].update(Duration=5.0,TotalSegmentCount=3,TotalPointCount=4)
assert motion['Curves'][0]['Segments'][-2:]==[5,0]
shutil.copy2(O/'sdk/secchan_trialB_r3.motion3.json',O/'motions/secchan_trialB_r3_initial_5_033.motion3.json')
(O/'sdk/secchan_trialB_r3.motion3.json').write_text(json.dumps(motion,indent=2))
modelpath=O/'sdk/secchan_trialB_r3.model3.json';model=json.loads(modelpath.read_text());model['FileReferences']['Motions']={'Exercise':[{'File':'secchan_trialB_r3.motion3.json','FadeInTime':0.0,'FadeOutTime':0.0}]};modelpath.write_text(json.dumps(model,indent=2))
refs=model['FileReferences'];paths=[refs['Moc']]+refs['Textures']+[x['File'] for group in refs['Motions'].values() for x in group]
if 'DisplayInfo' in refs:paths.append(refs['DisplayInfo'])
for p in paths:assert (O/'sdk'/p).is_file(),p
moc=O/'sdk'/refs['Moc'];assert moc.read_bytes()[:4]==b'MOC3'
report=dict(native_sdk_export_succeeded=True,sdk_version='5.3',moc_header='MOC3',moc_bytes=moc.stat().st_size,model3_references_resolve=True,native_motion_duration_seconds=native_duration,motion_normalization='removed redundant 5.033s hold after unchanged final key at5.0s; updated duration and segment/point counts',motion_duration_seconds=motion['Meta']['Duration'],motion_segments=motion['Curves'][0]['Segments'],files=[dict(path=p,bytes=(O/'sdk'/p).stat().st_size,sha256=hashlib.sha256((O/'sdk'/p).read_bytes()).hexdigest()) for p in paths],runtime_playback_test='not performed in an independent SDK application; Editor native SDK export and file-reference checks passed')
(O/'sdk-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
