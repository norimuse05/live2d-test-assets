exec(open('tmp/mr2-rig-correct.py',encoding='utf-8').read().split('async def main():')[0])
VARIANT=sys.argv[1] if len(sys.argv)>1 else 'r3'
def sculpt(xy,q):
 # Image-led landmark displacement: near shoulder advances/down, far shoulder retreats/up;
 # the cardigan opening travels farther than either silhouette edge. Not a yaw-angle solver.
 x,y=xy.T;z=(x-896)* (1 if q>=0 else -1);a=abs(q)
 # Explicit mid-key sculpture, with less early narrowing than the endpoint.
 anchors=np.array([-320,-195,-100,0,100,195,320.]);end=np.array([14,14,35,50,-2,-50,-50.]);mid=np.array([4,4,14,22,4,-20,-20.])
 if VARIANT=='r4':end=np.array([18,18,46,78,0,-34,-34.]);mid=np.array([6,6,19,32,5,-14,-14.])
 target=mid*(a/.5) if a<=.5 else mid+(end-mid)*((a-.5)/.5)
 dx=np.interp(z,anchors,target)*(1 if q>=0 else -1)
 upper=smooth((1070-y)/320);arm=smooth((abs(x-896)-110)/65)
 head=1-smooth((y-410)/70)
 dx=(1-head)*dx*(upper+(1-upper)*arm)+head*(36*q)
 dy=np.interp(z,[-195,0,195],[14,0,-14])*a*(upper+(1-upper)*arm)*(1-head)
 xy[:,0]+=dx;xy[:,1]+=dy;return xy
async def main():
 T=O/'twist-resculpt';u=read(O/('stage2t-state.json' if (O/'stage2t-state.json').exists() else 'stage3c-state.json'))['front'];rig=read(O/'round2-rig.json');g=rig['MR2_TorsoTwist']['guid'];version=VARIANT;dest=O/'renders'/f'twist-resculpt-{version}'
 async with m.client() as s:
  obj=await raw(s,'object',dict(document_uid=u,object_guid=g));put(T/f'{version}-before-twist.json',obj)
  changed=await setwarp(s,u,g,np.array(rig['MR2_TorsoTwist']['canvas']),sculpt,'ExTorsoTwist');put(T/f'{version}-warp.json',changed)
  poses=[]
  for art in [0,4]:
   for q in [-1,-.5,0,.5,1]:
    for face in [False,True]:
     poses.append(dict(name=f'art{art}_{q}_{int(face)}'.replace('-','m').replace('.','_'),parameters=dict(ExExerciseActive=1,ExHandsLap=1 if art==4 else 0,ExArmArtR=art,ExArmArtL=art,ExTorsoTwist=q,ParamAngleX=30*q if face else 0)))
  await render(s,u,dest,poses);put(T/f'{version}-poses.json',poses)
  path=T/f'secchan_twist_resculpt_{version}.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));put(T/f'{version}-model.json',dict(path=str(path),sha256=sha(path)));states=read(O/('stage2t-state.json' if (O/'stage2t-state.json').exists() else 'stage3c-state.json'));put(T/'state.json',states);await m.call(s,'release_renderers',dict(document_uid=u))
 sheet=Image.new('RGB',(1750,800),'#503C28');d=ImageDraw.Draw(sheet)
 for i,p in enumerate([p for p in poses if p['parameters']['ExArmArtR']==0]):
  col=i//2;row=i%2;im=composite(Image.open(dest/(p['name']+'.png'))).crop((260,50,640,470)).resize((350,387));sheet.paste(im,(col*350,row*400));d.text((col*350+5,row*400+387),p['name'],fill='white')
 sheet.save(T/f'{version}-contact.png');print('SCULPT SAVED',version,flush=True)
asyncio.run(main())
