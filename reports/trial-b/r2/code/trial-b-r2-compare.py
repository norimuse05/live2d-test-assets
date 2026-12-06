import sys,json
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\trial-b-r2-results');E=O/'evidence';E.mkdir(exist_ok=True)
out=Image.new('RGB',(1200,740),'white');d=ImageDraw.Draw(out)
for row,v in enumerate([15,30]):
 for col,(label,root,seq) in enumerate([('Before',Path(r'C:\live2d-test\trial-b-results'),'sequence'),('After',O,'sequence-final')]):
  im=Image.open(root/'renders'/seq/f'frame_{v*2:03d}.png').convert('RGBA');bg=Image.new('RGBA',im.size,(248,248,244,255));bg=Image.alpha_composite(bg,im).convert('RGB')
  piece=bg.crop((363,527,516,651));piece=piece.resize((520,420))
  piece.thumbnail((570,325));x=col*600;y=row*370;out.paste(piece,(x+10,y+35));d.text((x+10,y+10),label+f' ExKneeR={v}',fill='black')
out.save(E/'far-knee-render-before-after.png')
im=Image.open(O/'renders/sequence-final/frame_060.png').convert('RGBA');bg=Image.new('RGBA',im.size,(248,248,244,255));Image.alpha_composite(bg,im).convert('RGB').save(E/'full-extension-after.png')
print(str(E/'far-knee-render-before-after.png'))
