exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
defs={p.stem:read(p) for p in (B/'before').glob('*.json')};rows=read(B/'probe-geometry.json')['poses'];scale=1019/1792
def embed(n,p):
 o=defs[n];x=np.array(o['source_positions']).reshape(-1,2);tr=np.array(o['indices']).reshape(-1,3);p=np.array(p)
 for t in tr:
  q=x[t]
  if np.any(p<q.min(0)) or np.any(p>q.max(0)):continue
  a=np.vstack([q.T,np.ones(3)])
  if abs(np.linalg.det(a))<1e-8:continue
  w=np.linalg.solve(a,np.r_[p,1])
  if w.min()>=-.001:return t,w
 raise RuntimeError((n,p))
points={'jaw':('face',[894,463]),'collar':('neck',[894,540]),'clavicle_r':('neck',[854,515]),'clavicle_l':('neck',[934,515])};emb={k:embed(*v) for k,v in points.items()};out=[];caps=read(STEP3/'cap-preservation.json')
for row in rows:
 obs={o['guid']:o for o in row['objects']};ps={}
 for k,(n,p) in points.items():
  t,w=emb[k];xy=w@np.array(obs[defs[n]['guid']]['canvas_positions']).reshape(-1,2)[t];ps[k]=(xy*scale+[450,30]).tolist()
 gaps={}
 for r in caps:
  x=np.array(obs[r['guid']]['canvas_positions']).reshape(-1,2);y=np.array(obs[r['source_guid']]['canvas_positions']).reshape(-1,2);gaps[r['side']]=float(np.linalg.norm(x-y[r['cap_vertex_to_source']],axis=1).max()*scale)
 out.append(dict(pose=row['name'],landmarks_1080p=ps,visible_neck_length_proxy=ps['collar'][1]-ps['jaw'][1],max_cap_to_original_match_error_1080p=gaps))
ref=out[0]
for row in out:row['landmark_rise_1080p']={k:ref['landmarks_1080p'][k][1]-p[1] for k,p in row['landmarks_1080p'].items()}
put(B/'landmark-probe.json',dict(method='Barycentric embedding of R6 validated material landmarks into current actual evaluated meshes; not a whole-image topmost-arm silhouette measurement.',rows=out));print(json.dumps(out[:5]),flush=True)
