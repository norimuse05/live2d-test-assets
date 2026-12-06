import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import Group,PixelLayer
O=Path(r'C:\live2d-test\full-body-r2-results');M=O/'materials';F=O/'final-materials';F.mkdir(exist_ok=True);a=json.loads((O/'materials-audit.json').read_text());order=a['order'];meta=a['meta']
def im(n):return Image.open(M/(n+'.png')).convert('RGBA')
def add(parent,n,p,visible=True):
 bb=p.getbbox()
 if not bb:return
 bb=(max(0,bb[0]-16),max(0,bb[1]-16),min(1024,bb[2]+16),min(1536,bb[3]+16));l=PixelLayer.frompil(p.crop(bb),parent,n,top=bb[1]+128,left=bb[0]+384);l.visible=visible;return l
for kind in ['cubism','manuscript']:
 psd=PSDImage.new('RGBA',(1792,1792))
 if kind=='manuscript':
  archive=Group.new(psd,'ARCHIVE_ORIGINAL_LEFT_UPPERARM_NOT_RENDERED');archive.visible=False
  for t in ['ext','base']:add(archive,'upperarm_l_original_'+t,im('upperarm_l_'+t))
 for n in order:
  source=im('upperarm_l_canonical' if n=='upperarm_l' else 'cardigan_front_l_joint_local' if n=='cardigan_front_l' else n)
  if kind=='cubism':
   l=add(psd,n,source)
   if l:l.opacity=255 if meta[n]['default_visible'] else 0
  else:
   g=Group.new(psd,n);g.visible=meta[n]['default_visible']
   if n=='upperarm_l':
    for t in ['ext','base']:add(g,n+'_'+t+'_mirrored_right_drawing',im('upperarm_r_'+t).transpose(Image.Transpose.FLIP_LEFT_RIGHT))
   elif n=='cardigan_front_l':
    oldbase=im(n+'_base');oldext=im(n+'_ext');under=im('cardigan_front_r');p=np.array(under.transpose(Image.Transpose.FLIP_LEFT_RIGHT));p[590:,:,3]=0
    ext=Image.alpha_composite(Image.fromarray(p),oldext);add(g,n+'_ext_joint_underlay',ext);add(g,n+'_base',oldbase)
   else:
    for t in ['ext','base']:add(g,n+'_'+t,im(n+'_'+t))
  if kind=='cubism':source.save(F/(n+'.png'))
 path=F/f'secchan_fullbody_final_{kind}.psd';psd.save(path);re=PSDImage.open(path);print('FINAL PSD',kind,len(re),path.stat().st_size,flush=True)
json.dump({'logical_parts':45,'model_meshes':47,'canvas':[1792,1792],'master_offset':[384,128],'source_preservation':'Original L upperarm base/ext archived hidden; active L upperarm is an explicitly authored mirrored-R replacement drawing. Left forearm blue band and hand stay original. All other original base RGB retained.','left_cardigan_extension':'R same-cloth mirrored support, limited to original y<590; original L pixels and buttons in front','psd_is':'Input material; approved model also includes documented topology/keyform shaping and same-material shoulder mesh split. PSD alone is not the final posed model.'},open(F/'source-revisions.json','w'),indent=2)
