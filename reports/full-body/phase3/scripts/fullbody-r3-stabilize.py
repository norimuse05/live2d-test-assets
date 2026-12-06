import sys,json,asyncio
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'full-body-r2-results';OUT='full-body-r2-results';U=json.loads((O/'state.json').read_text())['uid'];rig=json.loads((O/'rig.json').read_text())
def area(p,tri):
 a,b,c=p[tri[:,0]],p[tri[:,1]],p[tri[:,2]];d=b-a;e=c-a;return d[:,0]*e[:,1]-d[:,1]*e[:,0]
async def main():
 audit=[]
 async with m.client() as s:
  for n in ['cardigan_front_r','cardigan_front_l','upperarm_l']:
   g=rig['objects'][n];o=await m.call(s,'object',dict(document_uid=U,object_guid=g));pid='ExArmRaise'+('R' if n.endswith('_r') else 'L');forms=sorted(o['forms'],key=lambda f:f['keys'][0][pid]);values=[f['keys'][0][pid] for f in forms];arr=np.array([f['positions'] for f in forms]).reshape(len(forms),-1,2);neutral=arr[0].copy();source=np.array(o['source_positions']).reshape(-1,2);tri=np.array(o['indices']).reshape(-1,3);ref=area(source,tri);valid=np.abs(ref)>.05
   if n.startswith('cardigan_front'):factor=0;minratio=1.
   else:
    for factor in [1,.85,.7,.55,.4,.25,0]:
     proposal=neutral+(arr-neutral)*factor;minratio=1e9
     for v in np.linspace(0,30,601):
      k=min(len(values)-2,max(0,int(np.searchsorted(values,v,side='right')-1)));t=(v-values[k])/(values[k+1]-values[k]);p=proposal[k]*(1-t)+proposal[k+1]*t;ratio=area(p,tri)[valid]/ref[valid];minratio=min(minratio,float(ratio.min()))
     if minratio>.12:break
   for f,p in zip(forms,neutral+(arr-neutral)*factor):await m.call(s,'set_form_positions',dict(document_uid=U,object_guid=g,form_guid=f['guid'],positions=p.reshape(-1).tolist(),compact=True))
   audit.append(dict(mesh=n,displacement_factor=factor,min_area_ratio=minratio,samples=601,source_triangle_area_threshold_twice_px2=.05));print(audit[-1],flush=True)
  (O/'stability-correction-r3.json').write_text(json.dumps(audit,indent=2))
  print(await m.call(s,'save_as_new',dict(document_uid=U,path=OUT+'/backups/secchan_fullbody_step10_stability_r3.cmo3')),flush=True)
asyncio.run(main())
