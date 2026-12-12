exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import shutil,subprocess
R2=Z/'shoulder-r2';V2=Z/'video-shoulder-r2'
while not (R2/'render-index.json').exists():time.sleep(1)
while not (Z/'03_shoulders-media-index.json').exists() or not read(Z/'03_shoulders-media-index.json')['clean'][0].startswith(str(Z/'composed-shoulder-r2')):time.sleep(1)
# The media index is written only after all three encoders exit successfully.
archive=Z/'archive/circle3';archive.mkdir(parents=True,exist_ok=True)
for p in V2.glob('*.mp4'):
 target=Z/'video'/p.name
 if not (archive/p.name).exists():shutil.copy2(target,archive/p.name)
 shutil.copy2(p,target)
index=read(Z/'render-index.json');index.update(read(R2/'render-index.json'));put(Z/'render-index.json',index);put(Z/'state.json',dict(uid=read(Z/'shoulder-probe-state.json')['uid'],shoulder_field=read(R2/'state.json')['shoulder_field'],saved_copy=str(Z/'secchan_zoom_step03_smooth_circle.cmo3'),protected_after=read(Z/'protected-before.json')))
subprocess.run([sys.executable,'-u','tmp/ep01-zoom-close-copy.py'],check=True)
subprocess.run([sys.executable,'-u','tmp/ep01-zoom-track-summary.py'],check=True)
print('SMOOTH SHOULDER SELECTED; START FINAL CHECKS',flush=True)
