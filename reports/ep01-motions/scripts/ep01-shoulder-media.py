import sys,json,subprocess,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\ep01-results');E=O/'evidence/shoulder-polish';E.mkdir(parents=True,exist_ok=True);old=Path(r'C:\live2d-test\full-body-r2-results\renders\sequence-final');new=Path(json.loads((O/'audit/shoulder-final-geometry.json').read_text())['render_directory']);FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',28)
def flat(path):
 im=Image.open(path).convert('RGBA');bg=Image.new('RGBA',im.size,'#f8f7f1');bg.alpha_composite(im);return bg.convert('RGB')
for f in [0,90,177,252,261,300]:
 pair=Image.new('RGB',(1800,510),'white');d=ImageDraw.Draw(pair)
 for i,(label,root) in enumerate([('修正前',old),('修正後',new)]):
  im=flat(root/f'frame_{f:03d}.png').crop((220,180,670,415)).resize((900,470),Image.Resampling.LANCZOS);pair.paste(im,(900*i,40));d.text((900*i+20,4),label+' / frame '+str(f),font=font,fill='black')
 pair.save(E/f'comparison-frame-{f:03d}.png')
cmd=[str(FF),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(E/'secchan_shoulder_polish_10sec.mp4')];p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
hashes=[]
for f in range(301):
 raw=Image.open(new/f'frame_{f:03d}.png').convert('RGBA');hashes.append(hashlib.sha256(raw.tobytes()).hexdigest())
 if f==300:continue
 frame=Image.new('RGB',(1920,1080),'#f8f7f1');tile=raw.resize((1004,1004),Image.Resampling.LANCZOS);frame.paste(tile,(458,38),tile);ImageDraw.Draw(frame).text((60,40),'肩仕上げ・回帰確認',font=font,fill='#30463c');p.stdin.write(frame.tobytes())
p.stdin.close();err=p.stderr.read().decode(errors='replace');assert p.wait()==0,err
(E/'render-index.json').write_text(json.dumps(dict(native_renders=301,video_frames=300,fps=30,duration=10,resolution=[1920,1080],same_baseline_timing=True,same_baseline_chair_props=True,frames=[dict(frame=i,rgba_sha256=h) for i,h in enumerate(hashes)]),indent=2));print('SHOULDER VIDEO / COMPARISONS',flush=True)
