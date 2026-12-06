import sys,json
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image
O=Path(r'C:\live2d-test\trial-b-r3-results');D=O/'art-inputs';D.mkdir(exist_ok=True)
for v in [15,30]:
 im=Image.open(O/'renders/smooth'/f'knee_{v}.png').convert('RGBA');bg=Image.new('RGBA',im.size,(248,248,244,255));bg=Image.alpha_composite(bg,im).convert('RGB')
 crop=(430,780,1000,1160);bg.crop(crop).resize((1140,760),Image.Resampling.LANCZOS).save(D/f'knee-{v}-edit.png')
im=Image.open(O/'materials/static_body.png').convert('RGBA');bg=Image.new('RGBA',im.size,(248,248,244,255));bg=Image.alpha_composite(bg,im).convert('RGB')
bg.crop((185,1320,455,1510)).resize((1080,760),Image.Resampling.LANCZOS).save(D/'far-shoe-edit.png')
(D/'coordinates.json').write_text(json.dumps(dict(knee_crop_canvas=[430,780,1000,1160],knee_scale=2,far_shoe_crop_master=[185,1320,455,1510],far_shoe_scale=4)))
print(str(D))
