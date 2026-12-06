import sys,json,hashlib,subprocess,zipfile,shutil
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw
from psd_tools import PSDImage
O=Path(r'C:\live2d-test\trial-b-r2-results');E=O/'evidence';M=O/'materials'
psds=[]
for n in ['secchan_trialB_r2_cubism','secchan_trialB_r2_manuscript']:
 p=M/(n+'.psd');psd=PSDImage.open(p);items=[]
 for l in psd:
  arr=l.topil();items.append(dict(name=l.name,bbox=list(l.bbox),width=l.width,height=l.height))
 psds.append(dict(file=p.name,width=psd.width,height=psd.height,layers=items,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size,writer='psd-tools 1.27.0'))
(O/'psd-verified.json').write_text(json.dumps(psds,indent=2))
# Every manuscript base/ext is also shown independently for review.
names=['thigh_r_base','shin_r_base','shin_r_ext','foot_r_base','foot_r_ext','static_body_base','static_body_ext']
cw,ch=330,410;out=Image.new('RGB',(cw*3,(ch+30)*len(names)),'white');d=ImageDraw.Draw(out)
for row,n in enumerate(names):
 im=Image.open(M/(n+'.png'));im=im.crop(im.getbbox());im.thumbnail((cw-20,ch-20))
 for col,back in enumerate(['checker','white','black']):
  bg=Image.new('RGB',(cw,ch),'black' if back=='black' else 'white');bd=ImageDraw.Draw(bg)
  if back=='checker':
   for y in range(0,ch,16):
    for x in range(0,cw,16):bd.rectangle((x,y,x+15,y+15),fill=(205,205,205) if (x//16+y//16)%2 else (245,245,245))
  bg.paste(im,((cw-im.width)//2,(ch-im.height)//2),im);out.paste(bg,(col*cw,row*(ch+30)+30));d.text((col*cw+6,row*(ch+30)+8),n+' / '+back,fill='black')
out.save(E/'manuscript-base-ext-contact-sheet.png')
ff=Path('tmp/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe').resolve()
movie=E/'secchan_trialB_DIAGNOSTIC_5sec_1080p.mp4'
subprocess.run([str(ff),'-y','-v','error','-i',str(movie),'-vf','select=eq(n\,60)','-frames:v','1',str(E/'encoded-video-frame060.png')],check=True)
im=Image.open(E/'encoded-video-frame060.png')
im.crop((795,570,980,715)).save(E/'encoded-knee-frame060-actual-pixels.png')
im.crop((840,850,1010,975)).save(E/'encoded-farshoe-frame060-actual-pixels.png')
decoded=subprocess.run([str(ff),'-v','info','-i',str(movie),'-f','null','-'],capture_output=True,text=True,check=True)
(O/'video-decode-verification.txt').write_text(decoded.stderr)
with zipfile.ZipFile(E/'source-and-model-backups-NOT-APPROVED.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(M.glob('*.psd')):z.write(p,'materials/'+p.name)
 for p in sorted((O/'backups').glob('secchan_trialB_r2_*.cmo3')):z.write(p,'backups/'+p.name)
 for p in sorted((O/'motions').glob('secchan_trialB_r2_final.*')):z.write(p,'motions/'+p.name)
 for p in sorted(M.glob('*_base.png'))+sorted(M.glob('*_ext.png')):z.write(p,'materials/'+p.name)
print(json.dumps(dict(psds=psds,video_decoded_successfully=True,archive_bytes=(E/'source-and-model-backups-NOT-APPROVED.zip').stat().st_size)))
