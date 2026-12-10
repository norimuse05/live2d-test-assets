exec(open('tmp/ep04-common.py',encoding='utf-8').read())
def embed(obj,points):
 src=np.array(obj['source_positions']).reshape(-1,2);tri=np.array(obj['indices']).reshape(-1,3);p=np.array(points);W=np.zeros((len(p),len(src)));done=np.zeros(len(p),bool)
 for tr in tri:
  a=src[tr];M=np.vstack([a.T,np.ones(3)])
  if abs(np.linalg.det(M))<1e-8:continue
  sel=np.flatnonzero(~done&np.all(p>=a.min(0)-.01,axis=1)&np.all(p<=a.max(0)+.01,axis=1))
  if not len(sel):continue
  w=np.linalg.solve(M,np.c_[p[sel],np.ones(len(sel))].T).T;ids=sel[w.min(1)>-.0001];W[ids[:,None],tr]=w[w.min(1)>-.0001];done[ids]=True
 return W,done
obj=read(B/'objects/foot_r.json');a=np.array(Image.open(B/'foot_r.png').convert('RGBA'));y,x=np.where(a[:,:,3]>200);pts=np.c_[x,y][::8]+[648,1433];W,done=embed(obj,pts);W=W[done];pts=pts[done];assert len(pts)>300
g=obj['guid'];stretch=json.loads(gzip.decompress((B/'stretch-geometry.json.gz').read_bytes()));ankle=json.loads(gzip.decompress((B/'ankle-geometry.json.gz').read_bytes()))
def world(row):return {o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in row['objects']}
ref=W@world(stretch[0])[g];frames=[]
for i,r in enumerate(ankle):
 p=W@world(r)[g];toe=p[pts[:,1]>1600].mean(0);frames.append(dict(frame=i,toe_centroid_1080p=(toe*1019/1792+[450,30]).tolist(),opaque_lowest_1080p=float(p[:,1].max()*1019/1792+30),rise_from_neutral_lowest_px=float((ref[:,1].max()-p[:,1].max())*1019/1792)))
toe=np.array([r['toe_centroid_1080p'] for r in frames]);a0=world(stretch[0]);fixed={}
for name in ['foot_l','shin_l','thigh_l','face','glasses']:
 inv=read(B/'inventory.json');o=next((o for o in inv['objects'] if o['name']==name),None)
 if o and o['guid'] in a0:
  fixed[name]=max(float(np.linalg.norm(world(r)[o['guid']]-a0[o['guid']],axis=1).max())*1019/1792 for r in ankle)
put(B/'foot-landmarks.json',dict(method='opaque alpha>200 source samples embedded barycentrically into Native evaluated mesh; 1019/1792 scale + (450,30)',sampled_opaque_points=len(pts),toe_total_x_span_px=float(np.ptp(toe[:,0])),toe_total_y_span_px=float(np.ptp(toe[:,1])),minimum_rise_from_neutral_lowest_px=min(r['rise_from_neutral_lowest_px'] for r in frames),maximum_rise_from_neutral_lowest_px=max(r['rise_from_neutral_lowest_px'] for r in frames),fixed_other_parts_max_vertex_displacement_px=fixed,frames=frames))
print('FOOT MEASURED',json.dumps(read(B/'foot-landmarks.json')|{'frames':'omitted'}),flush=True)
