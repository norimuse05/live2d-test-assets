exec(open('tmp/mr2-rig.py',encoding='utf-8').read().split('async def main():')[0])
import shutil
async def main():
 T=O/'stage2';A=T/'archive-12deg';A.mkdir(exist_ok=True)
 for f in ['model.json','demo-geometry.json','contrast-measurements.json','demo-video-verification.json']:
  if (T/f).exists() and not (A/f).exists():shutil.copy2(T/f,A/f)
 for f in ['trunk-demo-18sec-1080p.mp4','encoded-contact.png','key-pose-contact.png']:
  if (T/'evidence'/f).exists() and not (A/f).exists():shutil.copy2(T/'evidence'/f,A/f)
 u=read(O/'stage2-state.json')['front'];rig=read(O/'round2-rig.json')['MR2_TorsoSideBend'];g=rig['guid'];canvas=np.array(rig['canvas']);matrix=np.array(rig['canvas_to_parent']);old=read(T/'front-unique-poses.json');mapping=read(E/'audit/all-frame-map.json');names=[]
 for seg in read(E/'motions/index.json'):
  if seg['model']!='front':continue
  rows=[r for r in mapping if r['segment']==seg['name']]
  names.extend(rows[i]['pose'] for i in [0,len(rows)//2,len(rows)-1])
 names.extend(r['pose'] for r in read(T/'regression-worst.json'));by={r['name']:r for r in old};selected=[dict(name=n,parameters=by[n]['parameters']) for n in dict.fromkeys(names)]
 async with m.client() as s:
  before=await raw(s,'object',dict(document_uid=u,object_guid=g));zero_before=next(f for f in before['forms'] if kv(f)['ExTorsoSideBend']==0)
  for f in before['forms']:
   v=kv(f)['ExTorsoSideBend']
   if v==0:continue
   out=bend(canvas.copy(),v);local=np.c_[out,np.ones(len(out))]@matrix;await m.call(s,'set_form_positions',dict(document_uid=u,object_guid=g,form_guid=f['guid'],positions=local.reshape(-1).tolist(),compact=True))
  after=await raw(s,'object',dict(document_uid=u,object_guid=g));zero_after=next(f for f in after['forms'] if kv(f)['ExTorsoSideBend']==0);assert digest(zero_before)==digest(zero_after)
  path=T/'secchan_round2_step02_front_polished.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));put(T/'model.json',dict(path=str(path),sha256=sha(path),stage=2,side_bend_nominal_degrees=6))
  root=O/'renders/stage2-demo-polished';await render(s,u,root,read(T/'demo-poses.json'));put(T/'demo-render.json',dict(directory=str(root)))
  check=O/'renders/stage2-neutral-after-polish';await render(s,u,check,selected);rows=[]
  for p in selected:
   a=np.array(Image.open(check/(p['name']+'.png')).convert('RGBA'));b=np.array(Image.open(by[p['name']]['image']).convert('RGBA'));assert np.array_equal(a,b),p['name'];rows.append(dict(name=p['name'],rgba_exact=True))
  put(T/'neutral-equivalence-after-polish.json',dict(modified_parameter='ExTorsoSideBend',modified_keys=[-1,-.5,.5,1],unchanged_zero_form_sha256=digest(zero_before),zero_form_exact=True,other_objects_and_parameters_modified=False,existing_EP01_uses_new_parameter_default_zero=True,actual_native_rechecks=rows,previous_model=read(A/'model.json'),current_model=read(T/'model.json'),reason='12-degree extreme brought blue wrist near bright lower backboard rim: E1 median 14.40. Six-degree maximum chosen for readable, modest seated movement without changing character or chair textures.'))
  await m.call(s,'release_renderers',dict(document_uid=u));print('TRUNK POLISHED',len(rows),'EP01 CHECKS EXACT',flush=True)
asyncio.run(main())
