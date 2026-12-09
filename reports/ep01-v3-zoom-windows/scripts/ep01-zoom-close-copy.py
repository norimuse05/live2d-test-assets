exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
async def main():
 assert (Z/'render-index.json').exists()
 async with m.client() as s:
  u=read(Z/'state.json')['uid'];before=read(Z/'protected-before.json');after={g:digest(await raw(s,'object',dict(document_uid=u,object_guid=g))) for g in before};assert before==after
  put(Z/'protected-final.json',after)
  r=await m.call(s,'close_saved',dict(document_uid=u,wait_seconds=20));print('CLOSED ONLY SAVED ZOOM COPY',r,flush=True)
asyncio.run(main())
