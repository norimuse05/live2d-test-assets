exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
def smooth_forms(obj):
 p0=np.array(next(f for f in obj['forms'] if all(v==0 for v in kv(f).values()))['positions']).reshape(-1,2);xx,yy=np.meshgrid(np.linspace(484,1307,15),np.linspace(418,1268,16));world=np.c_[xx.ravel(),yy.ravel()];A=np.linalg.lstsq(np.c_[world,np.ones(len(world))],p0,rcond=None)[0];assert np.max(abs(np.c_[world,np.ones(len(world))]@A-p0))<1e-5
 t=np.clip((world[:,1]-500)/170,0,1);gate=t*t*(3-2*t);wr=np.exp(-((world[:,0]-602)/200)**2)*gate;wl=np.exp(-((world[:,0]-1189)/200)**2)*gate;edits=[]
 for f in obj['forms']:
  v=kv(f);delta=np.c_[42*v['ExShoulderCircleX']*(wr-wl),32*v['ExShoulderCircleY']*(wr+wl)];pos=p0+delta@A[:2];edits.append(dict(operation='set_form_positions',arguments=dict(object_guid=obj['guid'],form_guid=f['guid'],positions=pos.ravel().tolist())))
 return edits
async def main():
 async with m.client() as s:
  u=read(Z/'shoulder-probe-state.json')['uid'];obj=read(Z/'source-objects/38a7c2eb-0b00-4f47-8d2f-dfaf280ad4a6.json');edits=smooth_forms(obj);plan=await m.call(s,'edit_batch',dict(document_uid=u,mode='plan',edits=edits));await m.call(s,'edit_batch',dict(document_uid=u,mode='apply',plan_id=plan['plan_id'],edits=edits));rows=read(Z/'03_shoulders-poses.json');poses=[dict(name=f'f{f}',parameters=rows[f]['parameters']) for f in [240,260,280,300,320,340,360]];await render(s,u,Z/'shoulder-smooth-probe',poses,size=2048);await m.call(s,'release_renderers',dict(document_uid=u));await m.call(s,'save_as_new',dict(document_uid=u,path=str(Z/'secchan_zoom_step03_smooth_circle.cmo3')))
  sheet=Image.new('RGB',(360*4,380*2),'#F7F3E9');font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',14)
  for i,p in enumerate(poses):
   im=composite(Image.open(Z/'shoulder-smooth-probe'/(p['name']+'.png')),'#F7F3E9').crop((480,410,980,910)).resize((360,360));sheet.paste(im,(i%4*360,i//4*380));ImageDraw.Draw(sheet).text((i%4*360+4,i//4*380+360),p['name'],font=font,fill='#2F4230')
  sheet.save(Z/'shoulder-smooth-contact.png');print('SMOOTH PROBE SAVED',u,flush=True)
asyncio.run(main())
