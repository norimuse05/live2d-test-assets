exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import shutil
OUT.mkdir(exist_ok=True,parents=True)
for folder in ['video','evidence','audit','motions','scripts','models']:(OUT/folder).mkdir(exist_ok=True)
for p in (B/'video').glob('*.mp4'):shutil.copy2(p,OUT/'video'/p.name)
for p in (B/'evidence').iterdir():shutil.copy2(p,OUT/'evidence'/p.name)
for name in ['cycle-audit.json','stretch-inversion-detail.json','foot-landmarks.json','candidate-rig.json','media-verification.json','source-preservation.json','editor.json','frame-map.json']:
 shutil.copy2(B/name,OUT/'audit'/name)
for p in (B/'motions').iterdir():
 if p.suffix in ['.can3','.json']:shutil.copy2(p,OUT/'motions'/p.name)
for name in ['ep04-common.py','ep04-probe.py','ep04-trial-build.py','ep04-cycles.py','ep04-media.py','ep04-measure.py','ep04-refine-audit.py','ep01-breath-common.py','mr2-common.py']:
 shutil.copy2(Path('tmp')/name,OUT/'scripts'/name)
shutil.copy2(B/'secchan_ep04_step02_ankle_candidate.cmo3',OUT/'models/secchan_ep04_trial_only_not_for_production.cmo3')
shutil.copy2(B/'foot_r.png',OUT/'evidence/foot_r-source-material.png')
selected={'upperarm_r','upperarm_l','forearm_r','forearm_l','hand_r','hand_l','Ep01_polish_upperarm_r','foot_r','foot_l','shin_r','shin_l','thigh_r','thigh_l','face','glasses'};inv=read(B/'inventory.json');names={o['guid']:o['name'] for o in inv['objects']}
raw_geometry=[]
for scene in ['stretch','ankle']:
 p=B/(scene+'-geometry.json.gz');data=json.loads(gzip.decompress(p.read_bytes()));rows=[]
 for row in data:rows.append(dict(name=row['name'],objects=[dict(o,name=names[o['guid']]) for o in row['objects'] if names.get(o['guid']) in selected]))
 (OUT/'audit'/(scene+'-selected-geometry.json.gz')).write_bytes(gzip.compress(json.dumps(rows,separators=(',',':')).encode()))
 raw_geometry.append(dict(scene=scene,local_full_geometry=str(p),sha256=sha(p),bytes=p.stat().st_size,endpoint_samples=len(data),selected_all_frame_geometry=scene+'-selected-geometry.json.gz'))
put(OUT/'audit/full-geometry-local-manifest.json',raw_geometry)
files=[]
for p in OUT.rglob('*'):
 if p.is_file() and p.name!='delivery-hashes.json':files.append(dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=sha(p)))
put(OUT/'audit/delivery-hashes.json',files);print('PUBLISHED FILES',len(files),'BYTES',sum(x['bytes'] for x in files),flush=True)
