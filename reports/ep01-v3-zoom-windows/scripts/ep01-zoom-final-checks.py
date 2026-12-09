exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import subprocess,shutil
P2=Z/'previews-r2';P2.mkdir(exist_ok=True)
preview=Path('tmp/ep01-zoom-previews.py').read_text(encoding='utf-8').replace("P=Z/'previews';","P=Z/'previews-r2';")
runner=Path('tmp/ep01-zoom-previews-final-run.py');runner.write_text(preview,encoding='utf-8',newline='\n')
jobs=[subprocess.Popen([sys.executable,'-u','tmp/ep01-zoom-verify.py']),subprocess.Popen([sys.executable,'-u',str(runner)])]
for p in jobs:assert p.wait()==0,'Final verification or preview failed'
subprocess.run([sys.executable,'-u','tmp/ep01-zoom-candidates.py'],check=True);subprocess.run([sys.executable,'-u','tmp/ep01-zoom-shoulder-dense.py'],check=True)
for name in ['frame-jump-candidates-contact.png','shoulder-arrow-comparison.png','shoulder-dense-contact.png']:shutil.copy2(Z/'previews'/name,P2/name)
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
checks=[]
for path in P2.glob('*.mp4'):
 c=av.open(str(path));st=c.streams.video[0];assert str(st.average_rate) in ('30','30/1') and len(c.streams.audio)==0
 expected=780 if path.name in ['460-window-comparison.mp4','window-in-main-1080p.mp4'] else 300 if path.name.startswith('02_neck') else 240;n=sum(1 for _ in c.decode(video=0));assert n==expected,(path,n,expected);checks.append(dict(file=path.name,frames=n,seconds=n/30,width=st.width,height=st.height,audio_streams=0,sha256=sha(path)));c.close()
assert len(checks)==8;put(Z/'final-audit/preview-verification.json',checks);print('ALL FINAL CHECKS PASSED',len(checks),flush=True)
