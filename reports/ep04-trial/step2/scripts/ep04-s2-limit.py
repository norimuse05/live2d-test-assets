exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
def area(x,t):
 q=x[t];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
async def main():
 out=[]
 async with m.client() as s:
  for n in ['cardigan_front_l','Ep01_polish_cardigan_front_l','upperarm_l_inner_base']:
   old=read(B/'before'/(n+'.json'));now=await raw(s,'object',dict(document_uid=U,object_guid=old['guid']));tr=np.array(old['indices']).reshape(-1,3);pairs=[]
   for a,b in zip(old['forms'],now['forms']):
    if a['positions']!=b['positions']:pairs.append((a,b,np.array(a['positions']).reshape(-1,2),np.array(b['positions']).reshape(-1,2)))
   def valid(factor):
    for a,b,x,y in pairs:
     ar=area(x,tr);nr=area(x+(y-x)*factor,tr);ok=abs(ar)>.001
     if np.any(nr[ok]/ar[ok]<.2):return False
    return True
   lo,hi=0,1
   for i in range(24):
    mid=(lo+hi)/2
    if valid(mid):lo=mid
    else:hi=mid
   fac=lo*.9
   for a,b,x,y in pairs:await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=old['guid'],form_guid=a['guid'],positions=(x+(y-x)*fac).reshape(-1).tolist(),compact=True))
   out.append(dict(name=n,applied_displacement_factor=fac,local_keyform_min_area_ratio_target=.2,changed_forms=len(pairs)));print('LIMIT',n,fac,flush=True)
  put(B/'candidate-C4-safety.json',out);ps=[dict(name=f'raise_{v:02d}',parameters=dict(read(B/'peak.json'),ExArmRaiseR=v,ExArmRaiseL=v)) for v in [15,22,24,26,28,30]]
  await render(s,U,B/'candidate-C4',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));sheet2([(p['name'],Image.open(B/'candidate-C4'/(p['name']+'.png'))) for p in ps],B/'candidate-C4-contact.png',3)
  await m.call(s,'save_as_new',dict(document_uid=U,path=str(B/'secchan_step07_area_limited_trial.cmo3')))
asyncio.run(main())
