"""Alpha topology candidates and temporal-change evidence; not an automatic visual pass."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\ep01-results');A=O/'audit';E=O/'evidence/frame-review';E.mkdir(parents=True,exist_ok=True)
mapping=json.loads((A/'all-frame-map.json').read_text());index=json.loads((O/'motions/index.json').read_text());lookup={};masks={};stats={}
for model in ['front','right','left']:
 for pose in json.loads((A/(model+'-unique-poses.json')).read_text()):
  key=(model,pose['name']);path=pose['image'];lookup[key]=path;im=np.array(Image.open(path).convert('RGBA'));mask=im[:,:,3]>=128;lab,n=ndi.label(mask);sizes=np.bincount(lab.ravel());regions=ndi.find_objects(lab);components=[]
  for label in np.argsort(sizes[1:])[::-1][:10]+1:
   if sizes[label]<4:continue
   sy,sx=regions[label-1];components.append(dict(area=int(sizes[label]),bbox=[sx.start,sy.start,sx.stop,sy.stop]))
  holes=ndi.binary_fill_holes(mask)&~mask;hl,hn=ndi.label(holes);hs=np.bincount(hl.ravel());hole_regions=ndi.find_objects(hl);hc=[]
  for label in np.argsort(hs[1:])[::-1][:15]+1:
   if hs[label]<4:continue
   sy,sx=hole_regions[label-1];hc.append(dict(area=int(hs[label]),bbox=[sx.start,sy.start,sx.stop,sy.stop]))
  masks[key]=np.packbits(mask);stats[key]=dict(rgba_sha256=hashlib.sha256(im.tobytes()).hexdigest(),alpha_pixels=int(mask.sum()),foreground_components=components,closed_hole_candidates=hc)
rows=[];worst={}
for seg in index:
 seq=[r for r in mapping if r['segment']==seg['name']];previous=None;sr=[]
 for row in seq:
  key=(row['model'],row['pose']);packed=masks[key];xor=int(np.unpackbits(packed^previous).sum()) if previous is not None else 0;previous=packed
  result={**row,**stats[key], 'alpha_change_from_previous_px':xor};rows.append(result);sr.append(result)
 ordered=sorted(sr[1:],key=lambda r:r['alpha_change_from_previous_px'],reverse=True);chosen=[]
 for r in ordered:
  if all(abs(r['frame']-c['frame'])>3 for c in chosen):chosen.append(r)
  if len(chosen)==6:break
 worst[seg['name']]=chosen
 ids=sorted(set([round(i*(len(seq)-1)/11) for i in range(12)]+[r['frame'] for r in chosen]));sheet=Image.new('RGB',(1600,((len(ids)+3)//4)*420),'white');draw=ImageDraw.Draw(sheet)
 for i,f in enumerate(ids):
  r=seq[f];im=Image.open(lookup[r['model'],r['pose']]).convert('RGBA');bg=Image.new('RGBA',im.size,(248,247,241,255));bg.alpha_composite(im);bg.thumbnail((400,390));x=(i%4)*400;y=(i//4)*420;sheet.paste(bg.convert('RGB'),(x,y+25));draw.text((x+8,y+6),seg['name']+' frame '+str(f),fill='black')
 sheet.save(E/(seg['name']+'-samples-and-change-candidates.jpg'),quality=93)
 for i,r in enumerate(chosen[:3]):
  f=r['frame'];pair=Image.new('RGB',(2048,1060),'white');d=ImageDraw.Draw(pair)
  for col,rr in enumerate([seq[f-1],r]):
   im=Image.open(lookup[rr['model'],rr['pose']]).convert('RGBA');bg=Image.new('RGBA',im.size,(248,247,241,255));bg.alpha_composite(im);pair.paste(bg.convert('RGB'),(col*1024,36));d.text((col*1024+12,8),'Frame '+str(rr['frame']),fill='black')
  pair.save(E/(seg['name']+'-change-'+str(i+1)+'.png'))
 print('RASTER',seg['name'],'worst frame',chosen[0]['frame'],'changed px',chosen[0]['alpha_change_from_previous_px'],flush=True)
(A/'all-frame-raster-candidates.json').write_text(json.dumps(dict(status='CANDIDATES: intentional gaps, pose switches and props require visual classification',frames=rows)))
(A/'temporal-change-candidates.json').write_text(json.dumps(worst,indent=2))
