exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
R2=Z/'shoulder-r2'
while not (R2/'tracks.json').exists():time.sleep(1)
tracks=read(Z/'tracks.json');tracks['03_shoulders']=read(R2/'tracks.json')['03_shoulders'];put(Z/'tracks.json',tracks);geo=[r for r in read(Z/'geometry-audit.json') if r['scene']!='03_shoulders']+read(R2/'geometry-audit.json');put(Z/'geometry-audit.json',geo)
source=Path('tmp/ep01-zoom-media.py').read_text(encoding='utf-8');cut=source.index('\nfor scene in SCENES:\n cleanimgs=[];');exec(source[:cut])
SCENES=['03_shoulders'];C=Z/'composed-shoulder-r2';C.mkdir(exist_ok=True);V=Z/'video-shoulder-r2';V.mkdir(exist_ok=True);rows={p['name']:p for p in read(R2/'03_shoulders-poses.json')}
for i,p in enumerate(rows.values()):look[p['name']]=R2/'renders'/f'batch_{i//40*40:04d}'/(p['name']+'.png')
exec(source[cut:])
print('SHOULDER R2 MEDIA READY',flush=True)
