import sys,json,urllib.request,zipfile,io,hashlib
from pathlib import Path
root=Path(r'C:\live2d-test\tools\material-python');sys.path.insert(0,str(root))
for name in ['psd-tools','attrs','typing-extensions','aggdraw']:
 meta=json.load(urllib.request.urlopen('https://pypi.org/pypi/'+name+'/json'))
 wheels=[x for x in meta['urls'] if x['filename'].endswith('.whl') and ('cp313-cp313-win_amd64' in x['filename'] or 'py3-none-any' in x['filename'])]
 if not wheels:print('NO COMPATIBLE WHEEL',name);continue
 f=wheels[0];data=urllib.request.urlopen(f['url']).read();assert hashlib.sha256(data).hexdigest()==f['digests']['sha256']
 with zipfile.ZipFile(io.BytesIO(data)) as z:z.extractall(root)
 print('INSTALLED',f['filename'],flush=True)
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from PIL import Image
O=Path(r'C:\live2d-test\trial-b-results');M=O/'materials'
for target,names in [('secchan_trialB_cubism',['thigh_r','shin_r','foot_r','static_body']),('secchan_trialB_manuscript',['thigh_r_base','shin_r_base','shin_r_ext','foot_r_base','foot_r_ext','static_body_base','static_body_ext'])]:
 psd=PSDImage.new('RGBA',(1536,1536))
 for n in reversed(names):
  im=Image.open(M/(n+'.png'));box=im.getbbox()
  if not box:continue
  PixelLayer.frompil(im.crop(box),psd,n,top=box[1],left=box[0]+384)
 psd.save(M/(target+'.psd'))
 loaded=PSDImage.open(M/(target+'.psd'))
 print('VALIDATED',target,loaded.size,[l.name for l in loaded])
