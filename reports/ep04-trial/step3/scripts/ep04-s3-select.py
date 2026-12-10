exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
async def main():
 async with m.client() as s:
  await m.call(s,'close_saved',dict(document_uid=U,wait_seconds=20))
  await raw(s,'open_project',dict(path=str(B/'secchan_step03_split_cap_candidate.cmo3'),wait_seconds=20))
  st=await raw(s,'status',dict(lightweight=True));uid=st['current_document_uid'];assert uid!='9cd891fbb0764acbab2079c5f5e56ac4'
  for side in ['r','l']:
   expected=read(B/f'cap-{side}-final.json');got=await raw(s,'object',dict(document_uid=uid,object_guid=expected['guid']));assert expected==got,side
  put(B/'selected-document.json',dict(document_uid=uid,selected_model=str(B/'secchan_step03_split_cap_candidate.cmo3'),reopen_cap_objects_exactly_match_audited_model=True,rejected_tighter_candidate=str(B/'secchan_step04_tighter_cap_candidate.cmo3')));print('SELECTED',uid,flush=True)
asyncio.run(main())
