exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
im=np.array(Image.open(B/'baseline/peak.png').convert('RGBA'));records=[];ev=read(B/'baseline-probe-geometry.json')['poses'][-1];world={o['guid']:o for o in ev['objects']}
points=[]
for side,box in [('r',(400,287,430,310)),('l',(598,287,624,312))]:
 x0,y0,x1,y1=box;mask=(im[y0:y1,x0:x1,3]>200)&(im[y0:y1,x0:x1,:3].max(2)<80);ys,xs=np.nonzero(mask);pts={(int(x+x0),int(y+y0)) for x,y in zip(xs,ys)};groups=[]
 while pts:
  seed=pts.pop();group=[seed];todo=[seed]
  while todo:
   x,y=todo.pop()
   for dx in [-1,0,1]:
    for dy in [-1,0,1]:
     q=(x+dx,y+dy)
     if q in pts:pts.remove(q);group.append(q);todo.append(q)
  groups.append(group)
 for g in groups:
  xs,ys=zip(*g);p=min(g,key=lambda p:abs(p[0]-sum(xs)/len(xs))+abs(p[1]-sum(ys)/len(ys)));points.append((p[0]+.5,p[1]+.5));print('COMPONENT',side,len(g),[min(xs),min(ys),max(xs),max(ys)],'sample',p,flush=True)
for op in (B/'before').glob('*.json'):
 o=read(op);meta=STEP2/'textures'/(o['name']+'.json')
 if not meta.exists():continue
 meta=read(meta);tex=np.array(Image.open(STEP2/'textures'/(o['name']+'.png')).convert('RGBA'));e=world[o['guid']]
 if e['opacity']<.5:continue
 xy=np.array(e['canvas_positions']).reshape(-1,2);src=np.array(o['source_positions']).reshape(-1,2);tris=np.array(o['indices']).reshape(-1,3);ts=xy[tris];lo=ts.min(1);hi=ts.max(1);mat=meta['image_to_source'];M=np.array([[mat[0],mat[1]],[mat[3],mat[4]]]);origin=np.array([mat[2],mat[5]])
 for point in points:
  p=np.array(point)*1.75;hits=np.nonzero(((p>=lo)&(p<=hi)).all(1))[0]
  for j in hits:
   a=np.vstack([ts[j].T,np.ones(3)])
   if abs(np.linalg.det(a))<1e-6:continue
   bary=np.linalg.solve(a,np.r_[p,1])
   if bary.min()<-.001:continue
   uv=bary@src[tris[j]];ip=np.rint(np.linalg.solve(M,uv-origin)).astype(int)
   if (ip>=0).all() and ip[0]<tex.shape[1] and ip[1]<tex.shape[0]:
    rgba=tex[ip[1],ip[0]].tolist()
    if rgba[3]>100:records.append(dict(name=o['name'],point=point,source=uv.tolist(),rgba=rgba))
put(B/'black-component-hit.json',records);print(json.dumps(records),flush=True)
strip=Image.new('RGB',(1400,300),'#F7F3E9');strip.paste(composite(Image.fromarray(im),'#F7F3E9').crop((390,280,640,330)).resize((1400,280)),(0,0));strip.save('tmp/ep04-s3-baseline-strip.png')
