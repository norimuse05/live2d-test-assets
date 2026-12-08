exec(open('tmp/mr2-r7-extra-checks.py',encoding='utf-8').read().split('\nasync def main():')[0])
from collections import Counter
async def main():
 u=read(T/'state.json')['front'];D={o['name']:o['guid'] for o in read(T/'input-inventory.json')['objects']};names=['cardigan_front_r','cardigan_front_l','cardigan_back','EP01_selected_r_neutral_upper','EP01_selected_l_neutral_upper'];objs={};mats={};samples={}
 async with m.client() as s:
  neutral=await raw(s,'evaluate',dict(document_uid=u,object_guids=[D[n] for n in names],poses=[dict(name='zero',parameters=BASE)],base_pose='default'));neutral={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in neutral['poses'][0]['objects']}
  for n in names:
   obj=objs[n]=await raw(s,'object',dict(document_uid=u,object_guid=D[n]));meta=read(T/'landmarks'/(n+'.json'));a=np.array(Image.open(T/'landmarks'/(n+'.png')).convert('RGBA'))[:,:,3];aff=np.array(meta['image_to_source']).reshape(2,3).T;mats[n]=(a,aff)
   if 'neutral_upper' not in n:continue
   src=np.array(obj['source_positions']).reshape(-1,2);tri=np.array(obj['indices']).reshape(-1,3);edges=Counter(tuple(sorted(e)) for tr in tri for e in [(tr[0],tr[1]),(tr[1],tr[2]),(tr[2],tr[0])]);pts=[]
   for e,c in edges.items():
    if c!=1:continue
    p=src[list(e)];v=p[0]+np.linspace(0,1,max(2,int(np.linalg.norm(p[1]-p[0]))+1))[:,None]*(p[1]-p[0]);pts.extend(v.tolist())
   edge=(a>128)&~ndimage.binary_erosion(a>128);yy,xx=np.where(edge);pts.extend((np.c_[xx,yy,np.ones(len(xx))]@aff).tolist());p=np.array(pts);pix=np.rint(p-aff[2]).astype(int);v=(pix[:,0]>=0)&(pix[:,0]<a.shape[1])&(pix[:,1]>=0)&(pix[:,1]<a.shape[0]);p=p[v];pix=pix[v];p=p[a[pix[:,1],pix[:,0]]>128];W,p=clipped_embed(obj,p);canvas=W@neutral[D[n]];side='r' if '_r_' in n else 'l';valid=(canvas[:,1]>490)&(canvas[:,1]<700)&((canvas[:,0]>np.median(neutral[D[n]][:,0])) if side=='r' else (canvas[:,0]<np.median(neutral[D[n]][:,0])));samples[n]=(W[valid],p[valid])
  ev=await raw(s,'evaluate',dict(document_uid=u,object_guids=[D[n] for n in names],poses=[dict(name=str(q),parameters=dict(BASE,ExTorsoTwist=q)) for q in [-1,1]],base_pose='default'));rows=[]
  for pose in ev['poses']:
   q=int(pose['name']);side='r' if q<0 else 'l';arm='EP01_selected_'+side+'_neutral_upper';data={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in pose['objects']};W,_=samples[arm];p=W@data[D[arm]];hit=np.zeros(len(p),bool)
   for n in ['cardigan_front_r','cardigan_front_l','cardigan_back']:
    obj=objs[n];tr=np.array(obj['indices']).reshape(-1,3);dst=data[D[n]];src=np.array(obj['source_positions']).reshape(-1,2);alpha,aff=mats[n]
    for ids in tr:
     v=dst[ids];A=np.stack([v[1]-v[0],v[2]-v[0]],axis=1)
     if abs(np.linalg.det(A))<1e-8:continue
     b=(p-v[0])@np.linalg.inv(A).T;inside=(b.min(axis=1)>=-1e-5)&(b.sum(axis=1)<=1.00001);ix=np.flatnonzero(inside)
     if not len(ix):continue
     sp=src[ids[0]]+b[ix,0,None]*(src[ids[1]]-src[ids[0]])+b[ix,1,None]*(src[ids[2]]-src[ids[0]]);pix=np.rint(sp-aff[2]).astype(int);ok=(pix[:,0]>=0)&(pix[:,0]<alpha.shape[1])&(pix[:,1]>=0)&(pix[:,1]<alpha.shape[0]);hit[ix[ok]]|=alpha[pix[ok,1],pix[ok,0]]>200
   rows.append(dict(q=q,far_arm=arm,inner_opaque_boundary_samples=len(p),inside_opaque_torso_count=int(hit.sum()),inside_opaque_torso_1080p=(450+p[hit,0]*SCALE).tolist()[:5],overlap_confirmed=bool(hit.any())))
  put(T/'occlusion-boundary-proof.json',dict(method='Opaque inner upper-arm mesh boundary at source y490..700; barycentric inverse into deformed torso texture, alpha>200. Occlusion draw order separately recorded.',rows=rows));print(rows,flush=True)
asyncio.run(main())
