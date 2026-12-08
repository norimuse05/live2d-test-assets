exec(open('tmp/mr2-common.py',encoding='utf-8').read())
async def main():
 stage=sys.argv[1] if len(sys.argv)>1 else '3';T=O/f'stage{stage}';u=read(O/f'stage{stage}-state.json')['front'];root=Path(read(T/'demo-render.json')['directory']);inv=read(O/'baseline/front-inventory.json');selected=[o for o in inv['objects'] if o['name'] in ['face','glasses','neck','hair_front','hair_back']];names={o['guid']:o['name'] for o in selected};base={'ExExerciseActive':1,'ExHandsLap':1,'ExArmArtR':4,'ExArmArtL':4}
 async with m.client() as s:d=await raw(s,'evaluate',dict(document_uid=u,object_guids=list(names),poses=[dict(name='neutral',parameters=base),dict(name='shrug',parameters=dict(base,ExShoulderShrug=1))],base_pose='default'))
 before={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in d['poses'][0]['objects']};head=[]
 for o in d['poses'][1]['objects']:
  delta=np.array(o['canvas_positions']).reshape(-1,2)-before[o['guid']];head.append(dict(name=names[o['guid']],median_delta_xy=np.median(delta,axis=0).tolist(),minimum_delta_xy=delta.min(0).tolist(),maximum_delta_xy=delta.max(0).tolist()))
 a=np.array(Image.open(root/'neutral.png').convert('RGBA'));b=np.array(Image.open(root/'shrug_1.png').convert('RGBA'));out=[]
 for name,box in [('red_shoulder',(305,220,365,325)),('blue_shoulder',(525,220,585,325))]:
  x0,y0,x1,y1=box;vals=[]
  for im in [a,b]:
   q=im[y0:y1,x0:x1].astype(float);mask=(q[:,:,1]>q[:,:,0]+12)&(q[:,:,1]>q[:,:,2]+25)&(q[:,:,3]>250);ys,xs=np.nonzero(mask);vals.append(int(ys.min()+y0))
  out.append(dict(region=name,ROI=list(box),neutral_y=vals[0],peak_y=vals[1],lift_native_render_px=vals[0]-vals[1],lift_1080p_px=(vals[0]-vals[1])*1019/896))
 put(T/'shoulder-lift.json',dict(method='Topmost opaque green silhouette within fixed shoulder ROIs at Native render 896x896; scaled to actual 1019x1019 placement in 1080p frame.',shoulders=out,head= head));print(json.dumps(dict(shoulders=out,head=head)),flush=True)
 sheet=Image.new('RGB',(560*3,590),'#201C18');draw=ImageDraw.Draw(sheet)
 for i,(f,label) in enumerate([('neutral','NEUTRAL'),('shrug_0_5','HALF'),('shrug_1','PEAK')]):im=composite(Image.open(root/(f+'.png'))).crop((265,60,630,430));im=im.resize((round(560*im.width/im.height),560),Image.Resampling.LANCZOS);sheet.paste(im,(i*560+(560-im.width)//2,30));draw.text((i*560+6,8),label,fill='white')
 sheet.save(T/'evidence/shoulder-neck-compare.png')
asyncio.run(main())
