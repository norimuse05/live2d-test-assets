exec(open('tmp/ep01-helpers.py',encoding='utf-8').read())
from PIL import Image
async def main():
 records=json.loads((O/'audit/flat-hand-art.json').read_text());land={(r['side'],r['kind']):r for r in json.loads((O/'audit/hand-band-landmarks.json').read_text())};cases=[('front_0_5',7.5,0,0,0,1),('front_1_5',22.5,0,0,1,2),('shoulder_0_5',0,1/6,0,0,1),('shoulder_1_5',0,.5,0,1,2),('shoulder_2_5',0,5/6,0,2,3),('elbow_2_5',30,.5,0,2,3),('lap',0,0,.5,0,4)];kinds=['neutral','mid','front','shoulder','lap'];rows=[]
 async with m.client() as s:
  meta={};moments={}
  for r in records:
   meta[r['mesh']]=await m.call(s,'object',dict(document_uid=U,object_guid=r['mesh'],geometry=True,form_guids=[]));im=np.array(Image.open(r['source']).convert('RGBA'));ys,xs=np.where(im[:,:,3]>=128);xy=np.c_[xs,ys]-np.array(r['crop'][:2]);moments[r['mesh']]=dict(center=xy.mean(0),cov=np.cov(xy.T,bias=True),wrist=np.array(land[r['side'],r['kind']]['wrist_distal_band'])-np.array(r['crop'][:2]))
  poses=[dict(name=n,parameters={'ExExerciseActive':1,'ExArmFrontR':f,'ExArmFrontL':f,'ExShoulderPose':e,'ExHandsLap':l}) for n,f,e,l,a,b in cases];d=await m.call(s,'evaluate',dict(document_uid=U,object_guids=list(meta),poses=poses,base_pose='default'))
  for case,pose in zip(cases,d['poses']):
   n,f,e,l,ia,ib=case;objects={r['guid']:r for r in pose['objects']}
   for side in ['r','l']:
    item=[]
    for idx in [ia,ib]:
     r=next(r for r in records if r['side']==side and r['kind']==kinds[idx]);g=r['mesh'];src=np.array(meta[g]['source_positions']).reshape(-1,2);can=np.array(objects[g]['canvas_positions']).reshape(-1,2);A=np.linalg.lstsq(np.c_[src,np.ones(len(src))],can,rcond=None)[0];err=float(np.max(np.abs(np.c_[src,np.ones(len(src))]@A-can)));assert err<.02;M=A[:2].T;t=A[2];mm=moments[g];item.append(dict(centroid=M@mm['center']+t,wrist=M@mm['wrist']+t,cov=M@mm['cov']@M.T))
    dc=float(np.linalg.norm(item[0]['centroid']-item[1]['centroid']));dw=float(np.linalg.norm(item[0]['wrist']-item[1]['wrist']));assert dc<.1 and dw<.1,(n,side,dc,dw);rows.append(dict(case=n,side=side,kinds=[kinds[ia],kinds[ib]],native_canvas_centroid_difference_px=dc,native_canvas_wrist_difference_px=dw))
 (O/'audit/hand-registration-proof.json').write_text(json.dumps(dict(status='PASS',method='same continuous pose, different drawings; actual Native mesh vertices map the source alpha centroid and measured wrist; not a comparison of two moving frames',rows=rows),indent=2));print('HAND REGISTRATION PASS',max(r['native_canvas_centroid_difference_px'] for r in rows),max(r['native_canvas_wrist_difference_px'] for r in rows),flush=True)
asyncio.run(main())
