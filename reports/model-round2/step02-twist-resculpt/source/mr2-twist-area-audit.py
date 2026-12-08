exec(open('tmp/mr2-common.py',encoding='utf-8').read())
T=O/f'stage{sys.argv[1]}';d=read(T/'visible-follow-evaluation.json');top=read(E/'audit/front-mesh-topology.json');zero={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in d['poses'][0]['objects']}
def area(a,tr):v=a[tr];p=v[:,1]-v[:,0];q=v[:,2]-v[:,0];return p[:,0]*q[:,1]-p[:,1]*q[:,0]
rows=[]
for p in d['poses']:
 for o in p['objects']:
  g=o['guid']
  if o['opacity']<.99 or g not in top:continue
  a=np.array(o['canvas_positions']).reshape(-1,2);tr=np.array(top[g]['indices']).reshape(-1,3);b=area(zero[g],tr);c=area(a,tr);valid=abs(b)>.05;rat=c[valid]/b[valid];rows.append(dict(pose=p['name'],name=top[g]['name'],minimum_triangle_area_ratio_to_current_neutral=float(rat.min(initial=1e20))))
put(T/'key-area-ratios-to-neutral.json',dict(method='Visible current art keyforms compared to ExTorsoTwist=0; excludes neutral triangles <=0.05 canvas pixel squared double-area',rows=rows));print('AREA RATIOS',sorted(rows,key=lambda r:r['minimum_triangle_area_ratio_to_current_neutral'])[:3],flush=True)
g='422a3352-75bf-4b5f-8dbb-d36ae22bda0b';o=next(o for p in d['poses'] if p['name']=='1' for o in p['objects'] if o['guid']==g);coords=np.array(o['canvas_positions']).reshape(-1,2);tr=np.array(top[g]['indices']).reshape(-1,3);idx=24;rec=dict(vertex_indices=tr[idx].tolist(),before_double_area=float(area(zero[g],tr)[idx]),after_double_area=float(area(coords,tr)[idx]),after_canvas_positions=coords[tr[idx]].tolist());put(T/'local-triangle-polish.json',rec)
sh=Image.new('RGB',(800,430),'#503C28');draw=ImageDraw.Draw(sh)
for j,(src,label) in enumerate([(O/'renders/stage2u-demo/key_1_0.png','BEFORE LOCAL POLISH'),(O/'renders/stage2v-demo/key_1_0.png','AFTER LOCAL POLISH')]):
 im=composite(Image.open(src));sh.paste(im.crop((470,375,510,430)).resize((290,399),Image.Resampling.NEAREST),(j*400+55,28));draw.text((j*400+8,8),label,fill='white')
sh.save(T/'evidence/local-polish-before-after.png')
