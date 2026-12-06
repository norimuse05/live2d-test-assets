import sys,json,asyncio,shutil
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'trial-b-r3-results';M=O/'materials';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig-art.json').read_text())
raw=Path(r'C:\Users\seita\.codex\generated_images\01a248e4-26dc-7d71-9fb9-b921eb64725b\exec-3a9fdc78-6172-4dd0-a955-b54e10a9ad4e.png');shutil.copy2(raw,O/'art-output/farshin.png')
body=np.array(Image.open(M/'static_body_clean_shoe.png').convert('RGBA'));out=body.copy();gen=np.array(Image.open(raw).convert('RGB').resize((150,380),Image.Resampling.LANCZOS));patch=body[970:1350,280:430].copy()
dist=ndi.distance_transform_edt(body[:,:,3]>128)[970:1350,280:430];yy,xx=np.mgrid[970:1350,280:430]
wt=np.clip((yy-985)/35,0,1)*np.clip((1338-yy)/25,0,1)*np.clip((dist-1)/3,0,1)
wt=wt*wt*(3-2*wt)
patch[:,:,:3]=np.clip(patch[:,:,:3]*(1-wt[:,:,None])+gen*wt[:,:,None],0,255).astype('uint8');out[970:1350,280:430]=patch
assert np.array_equal(out[:900],body[:900])
Image.fromarray(out).save(M/'static_body_final.png');Image.fromarray(out).crop((190,11,824,1504)).save(M/'static_body_final_material.png')
layers=[]
for n in ['leg_r_original','leg_r_mid','leg_r_extended','static_body_final']:
 im=np.array(Image.open(M/(n+'.png')).convert('RGBA'));mask=im[:,:,3]>=128;lab,num=ndi.label(mask);sizes=np.bincount(lab.ravel())[1:];holes=ndi.binary_fill_holes(mask)&~mask
 layers.append(dict(name=n,alpha_components=int(num),component_sizes=sorted([int(x) for x in sizes],reverse=True),closed_hole_pixels=int(holes.sum())))
audit=dict(layers=layers,upper_body_changed_pixels=0,generated_whole_images_used_as_master=False,far_shin_alpha_changed_pixels=0,source_paint_repair=True,mesh_paint_stretch_repair=False)
(O/'material-final-audit.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit),flush=True)
async def main():
 async with m.client() as s:
  print(await m.call(s,'replace_mesh_texture',dict(document_uid=U,object_guid=rig['objects']['static_body'],path='trial-b-r3-results/materials/static_body_final_material.png')),flush=True)
  print(await m.call(s,'save_as_new',dict(document_uid=U,path='trial-b-r3-results/backups/secchan_trialB_r3_step05_clean_materials.cmo3')),flush=True)
asyncio.run(main())
