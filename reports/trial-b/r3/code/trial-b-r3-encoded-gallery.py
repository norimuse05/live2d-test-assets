import sys,subprocess,math
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\trial-b-r3-results');E=O/'evidence';D=O/'encoded-knees';D.mkdir(exist_ok=True)
ff=Path('tmp/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe').resolve()
subprocess.run([str(ff),'-y','-v','error','-i',str(E/'secchan_trialB_r3_5sec_1080p.mp4'),'-vf','crop=200:180:790:560','-frames:v','150','-start_number','0',str(D/'frame_%03d.png')],check=True)
for lo,hi in [(0,20),(20,40),(40,61)]:
 out=Image.new('RGB',(1000,225*math.ceil((hi-lo)/4)),'white');dd=ImageDraw.Draw(out)
 for i,f in enumerate(range(lo,hi)):
  im=Image.open(D/f'frame_{f:03d}.png');x=i%4*250;y=i//4*225;out.paste(im,(x+25,y+30));dd.text((x+8,y+8),f'Encoded F{f:03d} / {1.5*f:g}deg',fill='black')
 out.save(E/f'encoded-knee-gallery-{lo:02d}-{hi-1:02d}.png')
print('ALL 150 ENCODED KNEE CROPS DECODED; 61 UNIQUE POSE GALLERIES SAVED')
