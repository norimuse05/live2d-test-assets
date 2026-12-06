import sys,asyncio,json
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image
import numpy as np
O=m.ROOT/'trial-b-r2-results';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig.json').read_text())
im=Image.open(O/'materials/static_body.png').crop((206,27,808,1488));old=Image.open(O/'materials/static-material-before-gap.png');assert im.size==old.size
count=int(np.any(np.array(im)!=np.array(old),axis=2).sum());assert count==50,count
im.save(O/'materials/static-material-gap-fixed.png')
async def main():
 async with m.client() as s:
  print(await m.call(s,'replace_mesh_texture',dict(document_uid=U,object_guid=rig['objects']['static_body'],path='trial-b-r2-results/materials/static-material-gap-fixed.png')),flush=True)
  print(await m.call(s,'save_as_new',dict(document_uid=U,path='trial-b-r2-results/backups/secchan_trialB_r2_step04_source_join.cmo3')),flush=True)
asyncio.run(main())
