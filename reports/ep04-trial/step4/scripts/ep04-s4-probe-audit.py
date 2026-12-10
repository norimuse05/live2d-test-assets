exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
rows=read(B/'probe-geometry.json')['poses'];before={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in rows[0]['objects']};ns={read(p)['guid']:p.stem for p in (B/'before').glob('*.json')}
result=[dict(pose=r['name'],max_vertex_deltas_1080p={ns[o['guid']]:round(float(np.linalg.norm(np.array(o['canvas_positions']).reshape(-1,2)-before[o['guid']],axis=1).max())*1019/1792,5) for o in r['objects']}) for r in rows[1:5]]
put(B/'probe-audit.json',result);print(json.dumps(result),flush=True)
for r in read(STEP3/'cap-rig.json'):
 cap=read(STEP3/('cap-'+r['side']+'-final.json'));src=read(STEP3/'before'/(r['source_name']+'.json'));print('CAP PARENT',r['side'],cap['parent_guid'],src['parent_guid'],flush=True)
for n in ['B-final-landmarks.json','shoulder-silhouette.json']:
 p=REPO/'reports/model-round2/final-B-R6/audit'/n;d=read(p);print(n,str(d)[:2600],flush=True)
