import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\ep01-results');records=json.loads((O/'audit/flat-hand-art.json').read_text());rows=[]
for r in records:
 im=Image.open(O/'materials'/f'flat_hand_{r["side"]}_{r["kind"]}.png').convert('RGBA');ref=Image.open(r['source']).convert('RGBA').crop(r['crop']);a=np.array(im);b=np.array(ref);assert np.array_equal(a,b);mask=a[:,:,3]>=128;lab,n=ndi.label(mask);sizes=np.bincount(lab.ravel())[1:];holes=ndi.binary_fill_holes(mask)&~mask;hl,hn=ndi.label(holes);hs=np.bincount(hl.ravel())[1:];rows.append(dict(side=r['side'],kind=r['kind'],source_rgba_identical=True,rgb_modified_pixels=0,alpha_modified_pixels=0,components=n,component_areas=sorted(sizes.tolist(),reverse=True),hole_candidate_areas=sorted(hs.tolist(),reverse=True),crop=r['crop'],material_sha256=hashlib.sha256(im.tobytes()).hexdigest()))
for bg in ['checker','white','black']:
 sheet=Image.new('RGB',(1600,650),'white');d=ImageDraw.Draw(sheet)
 for i,r in enumerate(records):
  tile=Image.new('RGBA',(320,300),'white' if bg=='white' else 'black')
  if bg=='checker':
   td=ImageDraw.Draw(tile)
   for yy in range(0,300,16):
    for xx in range(0,320,16):td.rectangle((xx,yy,xx+15,yy+15),fill='#eeeeee' if (xx//16+yy//16)%2 else '#bbbbbb')
  im=Image.open(O/'materials'/f'flat_hand_{r["side"]}_{r["kind"]}.png').convert('RGBA');im.thumbnail((290,260),Image.Resampling.LANCZOS);tile.alpha_composite(im,((320-im.width)//2,(300-im.height)//2));x=i%5*320;y=i//5*325;sheet.paste(tile.convert('RGB'),(x,y+25));d.text((x+8,y+7),r['side']+' '+r['kind'],fill='black')
 sheet.save(O/'evidence'/('flat-hand-source-'+bg+'.png'))
(O/'audit/flat-hand-source-qa.json').write_text(json.dumps(dict(status='SOURCE_CROP_EXACT; candidate topology is not an automatic visual pass',layers=rows),indent=2));print('FLAT HAND SOURCE QA',len(rows),'RGB/alpha difference=0',flush=True)
