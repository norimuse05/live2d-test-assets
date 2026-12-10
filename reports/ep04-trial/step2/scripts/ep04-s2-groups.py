exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
async def main():
 D={o['name']:o for o in read(FIRST/'inventory.json')['objects']};peak=read(B/'peak.json');images=[]
 async with m.client() as s:
  for side in ['r','l']:
   for part in ['upperarm','axilla_wedge','cardigan_shoulder_patch']:
    ns=[part+'_'+side,'Ep01_polish_'+part+'_'+side]
    for n in ns:await m.call(s,'set_visibility',dict(document_uid=U,object_guid=D[n]['guid'],visible=False))
    try:
     dest=B/'group-ablation'/(part+'_'+side);await render(s,U,dest,[dict(name='peak',parameters=peak)],1024);await m.call(s,'release_renderers',dict(document_uid=U));images.append(('without BOTH '+part+'_'+side,Image.open(dest/'peak.png')))
    finally:
     for n in ns:await m.call(s,'set_visibility',dict(document_uid=U,object_guid=D[n]['guid'],visible=True))
  sheet2(images,B/'group-ablation-contact.png',3)
asyncio.run(main())
