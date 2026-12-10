exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
async def main():
 out=[]
 async with m.client() as s:
  for r in read(B/'cap-rig.json'):
   meta=await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=r['guid'],path=str(B/'textures'/('cap-'+r['side']+'.png'))));old=read(STEP2/'textures'/(r['source_name']+'.json'));assert meta['material_guid']==old['material_guid'];out.append(dict(side=r['side'],same_material_guid=True,material_guid=meta['material_guid'],image_to_source_unchanged=meta['image_to_source']==old['image_to_source']))
 put(B/'material-audit.json',out)
 for v in [15,22]:
  a=np.array(Image.open(B/'candidate-B'/f'raise_{v:02d}.png'));b=np.array(Image.open(STEP2/'candidate-C5'/f'raise_{v:02d}.png'));assert np.array_equal(a,b),v
 print('MATERIALS AND 15/22 PNG IDENTICAL',out,flush=True)
asyncio.run(main())
