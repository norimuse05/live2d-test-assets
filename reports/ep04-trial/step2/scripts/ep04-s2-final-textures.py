exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 rows=read(B/'final/changes.json');checks=0
 async with m.client() as s:
  for row in rows:
   src=B/'textures'/(row['name']+'.png')
   if not src.exists():continue
   o=read(B/'before'/(row['name']+'.json'));dest=B/'final/textures-after'/(row['name']+'.png');dest.parent.mkdir(exist_ok=True)
   await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=o['guid'],path=str(dest)))
   same=Image.open(src).convert('RGBA').tobytes()==Image.open(dest).convert('RGBA').tobytes();assert same,row['name'];row['texture_rgba_unchanged']=same;checks+=1
 put(B/'final/changes.json',rows);print('FINAL TEXTURES',checks,flush=True)
asyncio.run(main())
