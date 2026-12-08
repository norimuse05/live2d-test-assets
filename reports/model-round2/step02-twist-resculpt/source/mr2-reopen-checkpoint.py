exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 stage=sys.argv[1] if len(sys.argv)>1 else '2c';T=O/f'stage{stage}';states=read(O/f'stage{stage}-state.json');old=states['front'];path=read(T/'model.json')['path'];assert sha(path)==read(T/'model.json')['sha256']
 async with m.client() as s:
  await m.call(s,'release_renderers',dict(document_uid=old));closed=await m.call(s,'close_saved',dict(document_uid=old,wait_seconds=20));print('CLOSED SAVED',json.dumps(closed),flush=True);opened=await m.call(s,'open_project',dict(path=path,wait_seconds=20));meta={k:opened[k] for k in ['document_uid','file','canvas_width','canvas_height','modified','drawables','materials','revision','opened'] if k in opened};put(T/'reopen-checkpoint.json',dict(old_document_uid=old,opened=meta,model_path=path,model_sha256=sha(path)));states['front']=opened['document_uid'];put(O/f'stage{stage}-state.json',states);put(T/'reopen-summary.json',dict(old_uid=old,new_uid=states['front'],file=path,sha256=sha(path),saved_unmodified=True));print('OPENED',json.dumps(meta),flush=True)
  status=await m.call(s,'status',dict(lightweight=True));put(T/'status-after-reopen.json',status);print('STATUS',json.dumps(status)[:4000],flush=True)
asyncio.run(main())
