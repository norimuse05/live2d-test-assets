import sys,json,math
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\full-body-r2-results'); I=O/'inspection-final'; M=O/'final-materials'
a=json.loads((O/'assembly-audit.json').read_text()); records=[]
for l in a['layers']:
 n=l['name']; p=Image.open(M/(n+'.png')).convert('RGBA'); mask=np.array(p)[:,:,3]>=128
 holes=ndi.binary_fill_holes(mask)&~mask; lab,num=ndi.label(holes); items=[]
 for j,s in enumerate(ndi.find_objects(lab),1):
  if s: items.append({'pixels':int((lab[s]==j).sum()),'bbox':[s[1].start,s[0].start,s[1].stop,s[0].stop]})
 records.append({'name':n,'holes':items,'components_pixels':l['components_pixels']})
names=[l['name'] for l in a['layers']]
for page in range(math.ceil(len(names)/6)):
 ns=names[page*6:page*6+6]; sheet=Image.new('RGB',(1080,len(ns)*290),'#dddddd'); draw=ImageDraw.Draw(sheet)
 for row,n in enumerate(ns):
  im=Image.open(M/(n+'.png')).convert('RGBA'); bb=im.getbbox()
  if bb: im=im.crop((max(0,bb[0]-8),max(0,bb[1]-8),min(1024,bb[2]+8),min(1536,bb[3]+8)))
  im.thumbnail((342,245),Image.Resampling.LANCZOS)
  for c,bg in enumerate(['checker','white','black']):
   tile=Image.new('RGBA',(360,260),bg if bg!='checker' else '#eeeeee')
   if bg=='checker':
    t=ImageDraw.Draw(tile)
    for y in range(0,260,16):
     for x in range(0,360,16):
      if (x//16+y//16)%2:t.rectangle((x,y,x+15,y+15),fill='#bbbbbb')
   tile.alpha_composite(im,((360-im.width)//2,(260-im.height)//2))
   sheet.paste(tile.convert('RGB'),(c*360,row*290+28));draw.text((c*360+6,row*290+4),n+' / '+bg,fill='black')
 sheet.save(I/f'single-layers-{page+1:02}.png')
(I/'hole-candidates.json').write_text(json.dumps(records,indent=2))
print(json.dumps({'pages':math.ceil(len(names)/6),'parts':len(names),'holes':[{r['name']:r['holes']} for r in records if r['holes']],'components':[{r['name']:r['components_pixels']} for r in records if len(r['components_pixels'])!=1]},indent=2))
