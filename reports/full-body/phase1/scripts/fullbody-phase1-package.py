import sys,json,hashlib,shutil
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw
from psd_tools import PSDImage
from psd_tools.api.layers import Group,PixelLayer
O=Path(r'C:\live2d-test\full-body-results\phase1');M=O/'materials';I=O/'inspection'
a=json.loads((O/'assembly-audit.json').read_text()); order=a['render_order'];by={p['name']:p for p in a['layers']}
size=tuple(a['canvas']);dx,dy=a['master_offset'];meta=[]
def add(parent,n,path,visible=True):
 im=Image.open(path).convert('RGBA');bb=im.getbbox()
 if not bb:return None
 bb=(max(0,bb[0]-16),max(0,bb[1]-16),min(1024,bb[2]+16),min(1536,bb[3]+16))
 layer=PixelLayer.frompil(im.crop(bb),parent,n,top=bb[1]+dy,left=bb[0]+dx);layer.visible=visible
 return layer
for kind in ['cubism','manuscript']:
 psd=PSDImage.new('RGBA',size)
 for n in order:
  if kind=='cubism':add(psd,n,M/(n+'.png'),by[n]['default_visible'])
  else:
   group=Group.new(psd,n);group.visible=by[n]['default_visible']
   add(group,n+'_ext',M/(n+'_ext.png'));add(group,n+'_base',M/(n+'_base.png'))
 path=M/f'DRAFT_NOT_APPROVED_secchan_fullbody_{kind}.psd';psd.save(path)
 loaded=PSDImage.open(path); assert loaded.size==size
 assert [l.name for l in loaded]==order
 errors=[]
 if kind=='cubism':
  for layer in loaded:
   full=Image.new('RGBA',size);full.paste(layer.topil(),layer.offset)
   expected=Image.new('RGBA',size);im=Image.open(M/(layer.name+'.png')).convert('RGBA');expected.paste(im,(dx,dy))
   x=np.array(full);y=np.array(expected);visible=(x[:,:,3]>0)|(y[:,:,3]>0)
   bad=int(np.count_nonzero(np.any(x[visible]!=y[visible],axis=1)))
   if bad:errors.append([layer.name,bad])
 assert not errors,errors
 meta.append({'file':path.name,'size':list(size),'top_level_layers':len(loaded),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'reopened_order_matches':True,'pixel_roundtrip_errors':errors if kind=='cubism' else 'not individually compared; base/ext structure reopened'})
 print('PSD',meta[-1],flush=True)
(O/'psd-validation.json').write_text(json.dumps(meta,indent=2))
# Evidence deliberately exposes the underlay. This is a material preview, not
# a Cubism render and not a completed blink test.
def comp(omit=set(),extras=set()):
 im=Image.new('RGBA',(1024,1536),(255,255,255,255))
 for n in order:
  if n.startswith('chair'):continue
  if n not in omit and (by[n]['default_visible'] or n in extras):im.alpha_composite(Image.open(M/(n+'.png')).convert('RGBA'))
 return im
eye_parts={n for n in order if n.startswith(('eye_white','iris','eyelid_upper','eyelid_lower'))}
previews=[('Neutral composition',comp()),('Face layer alone',Image.open(M/'face.png').convert('RGBA')),('Closed-eye material preview',comp(eye_parts,{'eyelid_closed_r','eyelid_closed_l'}))]
sheet=Image.new('RGB',(918,860),'white');d=ImageDraw.Draw(sheet)
for j,(title,im) in enumerate(previews):
 tile=Image.new('RGBA',(306,820),'white');crop=im.crop((375,75,630,345)).resize((765,810),Image.Resampling.NEAREST)
 # One large column per preview, scaled consistently without hiding seams.
 crop=im.crop((385,85,625,335)).resize((300,313),Image.Resampling.NEAREST)
 tile.alpha_composite(crop,(3,25));sheet.paste(tile.convert('RGB'),(306*j,30));d.text((306*j+5,5),title,fill='black')
 # A second enlarged eye/temple crop makes the exact remaining fault reviewable.
 crop=im.crop((407,170,608,232)).resize((300,93),Image.Resampling.NEAREST);white=Image.new('RGBA',crop.size,'white');white.alpha_composite(crop);sheet.paste(white.convert('RGB'),(306*j+3,405))
d.text((8,530),'DRAFT: facial underlay color seams and temple fragments remain.',fill='black')
d.text((8,550),'Material composition only. No Cubism rig / motion has been built.',fill='black')
sheet=sheet.crop((0,0,918,590));sheet.save(I/'face-gate-failure.png')
status={'phase':1,'gate':'FAIL_STOP_BEFORE_RIG','material_origin':'Codex-generated separation draft; this is not a finding that the approved source master is defective','inspection_passes':3,'parts_inspected':45,'backgrounds':['checker','white','black'],'contact_sheets':[f'inspection/single-layers-{i:02}.png' for i in range(1,9)],'blocking_findings':[{'layers':['face'],'issue':'Eye/glasses footprint seams and residual temple fragments remain in the hidden facial surface. Neutral reconstruction is exact but removing eye layers exposes seams.','evidence':'inspection/face-gate-failure.png'},{'layers':['shirt','thigh_r','thigh_l'],'issue':'Nearest-pixel extension produces striped/stretch-like underpaint at boundaries; motion-ready same-part repaint has not been established.','evidence':'inspection/single-layers-05.png / inspection/single-layers-06.png'},{'layers':['brow_r','brow_l','eyelid_upper_r','eyelid_upper_l','eyelid_lower_r','eyelid_lower_l','iris_r','iris_l','hair_back'],'issue':'Small fragments / holes remain; complete classification as intentional vs defect is not established, so global holes=0 or mixing=0 cannot be asserted.','evidence':'inspection/hole-candidates.json'}],'intentional_candidates':[{'layers':['glasses'],'description':'Two lens apertures are intentional; 2239 + 2224 pixels at alpha>=128.'},{'layers':['eyelid_upper_r'],'description':'Main 569-pixel opening is an eye aperture candidate; small holes are still unclassified.'},{'layers':['chair_legs'],'description':'Two independent chair legs are intentional.'},{'layers':['axilla_wedge_r','axilla_wedge_l'],'description':'Four components inherited from adopted A authored underlay. Kept independent, not claimed to be a new defect; shoulder motion validation is deferred.'}],'phase2':'NOT_STARTED','phase3':'NOT_STARTED','source_or_texture_modification_in_rig':False,'sdk_export':'NOT_ATTEMPTED: phase1 gate did not pass'}
(O/'gate-status.json').write_text(json.dumps(status,indent=2))
print('GATE',status['gate'],flush=True)
