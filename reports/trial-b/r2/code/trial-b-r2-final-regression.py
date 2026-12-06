import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
A=Path(r'C:\live2d-test\trial-b-results');B=Path(r'C:\live2d-test\trial-b-r2-results')
results={}
for n in ['thigh_r','shin_r','foot_r']:
 pa,pb=A/'materials'/f'{n}.png',B/'materials'/f'{n}.png'
 results[n]=dict(texture_byte_identical=pa.read_bytes()==pb.read_bytes())
old=json.loads((A/'geometry-final.json').read_text());new=json.loads((B/'geometry-final.json').read_text())
for n in results:
 results[n]['indices_identical']=old[n]['indices']==new[n]['indices']
 fa={f['keys'][0].get('ExKneeR',0):f['positions'] for f in old[n]['forms']};fb={f['keys'][0].get('ExKneeR',0):f['positions'] for f in new[n]['forms']}
 results[n]['keyform_positions_identical']=fa==fb
ia=np.array(Image.open(A/'renders/sequence/frame_000.png').convert('RGBA'));ib=np.array(Image.open(B/'renders/sequence-final/frame_000.png').convert('RGBA'))
d=np.max(np.abs(ia.astype('int16')-ib.astype('int16')),axis=2);core=ndi.binary_erosion((ia[:,:,3]>=250)&(ib[:,:,3]>=250),iterations=3)
static=np.array(Image.open(B/'materials/static_body.png').convert('RGBA'));mask=static[:,:,3]>=128;hl,hn=ndi.label(ndi.binary_fill_holes(mask)&~mask)
report=dict(scope='far-knee source only; original right-leg source textures and keyed positions unchanged',right_leg=results,neutral_source_composite_changed_pixels=json.loads((B/'far-knee-source-audit.json').read_text())['neutral_changed_pixels'],neutral_render_changed_rgba_pixels=int((d>0).sum()),neutral_render_changed_gt16_in_eroded_opaque_interior=int(((d>16)&core).sum()),static_layer_components=int(ndi.label(mask)[1]),static_layer_hole_candidates=int(hn),static_layer_hole_pixels=int((hl>0).sum()),static_holes_note='same intentional original-background gaps near glasses/waist; numerical candidates require visual inspection')
(B/'regression-audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
