exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import math
STAGE='2v';VERSION='r5';T=O/f'stage{STAGE}';T.mkdir(exist_ok=True);S=O/'twist-resculpt';u=read(S/'state.json')['front'];base=dict(ExExerciseActive=1,ExHandsLap=0,ExArmArtR=0,ExArmArtL=0,ExTorsoSideBend=0,ExShoulderShrug=0)
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def q_at(f):
 t=f/30
 if t<2:return ease(t/2)
 if t<3:return 1.
 if t<5:return 1-ease((t-3)/2)
 if t<6:return 0.
 if t<8:return -ease((t-6)/2)
 if t<9:return -1.
 if t<11:return -1+ease((t-9)/2)
 return 0.
async def main():
 poses=[];cache={};timelines={}
 def pose(parameters):
  key=digest(parameters)[:20];name='p_'+key
  if name not in cache:cache[name]=1;poses.append(dict(name=name,parameters=parameters))
  return name
 for face in [False,True]:
  rows=[]
  for f in range(361):
   q=round(q_at(f),6);h=round(30*q_at(min(360,f+3)),6) if face and f>0 else 0
   rows.append(dict(frame=f,pose=pose(dict(base,ExTorsoTwist=q,ParamAngleX=h)),body_value=q,head_value=h))
  timelines['face' if face else 'body']=rows
 for q in [-1,-.5,0,.5,1]:
  for face in [False,True]:poses.append(dict(name=f'key_{q}_{int(face)}'.replace('-','m').replace('.','_'),parameters=dict(base,ExTorsoTwist=q,ParamAngleX=30*q if face else 0)))
 async with m.client() as s:
  dest=O/f'renders/stage{STAGE}-demo'
  if '--reuse-verified-images' in sys.argv:assert all((dest/(p['name']+'.png')).is_file() for p in poses),'Missing Native pose PNG'
  else:await render(s,u,dest,poses)
  await m.call(s,'release_renderers',dict(document_uid=u))
 put(T/'demo-poses.json',poses);put(T/'demo-timeline.json',timelines['body']);put(T/'face-timeline.json',timelines['face']);put(T/'demo-render.json',dict(directory=str(O/f'renders/stage{STAGE}-demo')));put(O/f'stage{STAGE}-state.json',read(S/'state.json'));put(T/'model.json',read(S/f'{VERSION}-model.json'));print('TWIST DEMO RENDERED',len(poses),flush=True)
asyncio.run(main())
