import sys,json,subprocess
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\ep01-results');E=O/'evidence/levelup';E.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',26);FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve()
def flat(path):
 im=Image.open(path).convert('RGBA');bg=Image.new('RGBA',im.size,'#f8f7f1');bg.alpha_composite(im);return bg.convert('RGB')
info=json.loads((O/'audit/head-roundtrip-final.json').read_text());root=Path(info['render_directory']);out=E/'secchan_head_roundtrip_8sec.mp4';p=subprocess.Popen([str(FF),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
for f in range(240):
 im=flat(root/f'frame_{f:03d}.png').crop((300,55,590,300)).resize((710,600),Image.Resampling.LANCZOS);canvas=Image.new('RGB',(1280,720),'#f8f7f1');canvas.paste(im,(285,80));ImageDraw.Draw(canvas).text((40,20),'顔向き：正面 → 右 → 正面 → 左 → 正面',font=font,fill='#30463c');p.stdin.write(canvas.tobytes())
p.stdin.close();err=p.stderr.read().decode(errors='replace');assert p.wait()==0,err
sheet=Image.new('RGB',(1450,350),'#f8f7f1');d=ImageDraw.Draw(sheet)
for i,f in enumerate([0,60,120,180,240]):sheet.paste(flat(root/f'frame_{f:03d}.png').crop((300,55,590,300)),(i*290,60));d.text((i*290+12,15),f'frame {f}',font=font,fill='black')
sheet.save(E/'head-roundtrip-keyframes.png')
old=Path(r'C:\live2d-test\full-body-r2-results\renders\sequence-final\frame_000.png');new=O/'renders/reopen-after-r6/front/neutral.png';master=Path(r'C:\live2d-test\assets\reports\trial-b-side-r2\reference-front-used.png');ref=Image.new('RGBA',(1792,1792));ref.alpha_composite(Image.open(master).convert('RGBA'),(384,128));ref=ref.resize((896,896),Image.Resampling.LANCZOS);refbg=Image.new('RGBA',ref.size,'#f8f7f1');refbg.alpha_composite(ref);images=[refbg.convert('RGB'),flat(old),flat(new)];sheet=Image.new('RGB',(1320,700),'#f8f7f1');d=ImageDraw.Draw(sheet)
for i,(label,im) in enumerate(zip(['原画の左袖','前回：右袖の鏡像','今回：原画の左袖'],images)):
 sheet.paste(im.crop((495,255,635,460)).resize((420,615),Image.Resampling.LANCZOS),(440*i,65));d.text((440*i+8,15),label,font=font,fill='black')
sheet.save(E/'left-sleeve-neutral-comparison.png');print('LEVELUP MEDIA COMPLETE',flush=True)
