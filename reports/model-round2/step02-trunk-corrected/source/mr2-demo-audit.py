exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import subprocess
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
stage=sys.argv[1];T=O/f'stage{stage}';V=T/'evidence';V.mkdir(exist_ok=True);U=read(O/f'stage{stage}-state.json')['front'];poses=read(T/'demo-poses.json');timeline=read(T/'demo-timeline.json');root=Path(read(T/'demo-render.json')['directory']) if (T/'demo-render.json').exists() else O/'renders'/f'stage{stage}-demo'
def area(p,idx):q=p[idx];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
async def geometry():
 topology=read(E/'audit/front-mesh-topology.json');proof=read(E/'audit/front-geometry-equivalence.json');chosen=[g['canonical'] for g in proof['groups'] if 'chair' not in topology[g['canonical']]['name'].lower()];tri={g:np.array(topology[g]['indices']).reshape(-1,3) for g in chosen};ref={g:area(np.array(topology[g]['source_positions']).reshape(-1,2),tri[g]) for g in chosen};audit=[];neutral={}
 async with m.client() as s:
  zero=await raw(s,'evaluate',dict(document_uid=U,object_guids=chosen,poses=[dict(name='neutral',parameters=poses[0]['parameters'])],base_pose='default'))
  neutral={o['guid']:np.array(o['canvas_positions']) for o in zero['poses'][0]['objects']}
  active=[o['guid'] for o in zero['poses'][0]['objects'] if o['opacity']>.01 and topology[o['guid']]['visible']]
  controls=lambda p:{k:v for k,v in p.get('parameters',{}).items() if not k.startswith('ExTorso') and k!='ExShoulderShrug'}
  for start in range(0,len(poses),15):
   chunk=poses[start:start+15];selected=active if all(controls(p)==controls(poses[0]) for p in chunk) else chosen
   data=await raw(s,'evaluate',dict(document_uid=U,object_guids=selected,poses=chunk,base_pose='default'))
   for p in data['poses']:
    issues=[];minratio=1e30;fixed=0;head={}
    for o in p['objects']:
     g=o['guid']
     if o['opacity']<.01 or not topology[g]['visible']:continue
     coords=np.array(o['canvas_positions']).reshape(-1,2);r=ref[g];cur=area(coords,tri[g]);valid=abs(r)>.05;rat=cur[valid]/r[valid];minratio=min(minratio,float(rat.min(initial=1e30)));inv=int(np.count_nonzero(rat<-.0001));deg=int(np.count_nonzero(abs(cur[valid])<1e-4))
     if inv or deg:issues.append(dict(name=topology[g]['name'],inverted=inv,degenerate=deg))
     if topology[g]['name'] in ['pelvis','thigh_r','thigh_l','shin_r','shin_l','foot_r','foot_l']:fixed=max(fixed,float(np.max(abs(np.array(o['canvas_positions'])-neutral[g]))))
     if topology[g]['name'] in ['glasses','face','neck','hair_front','hair_back']:head[topology[g]['name']]=float(np.max(abs(np.array(o['canvas_positions'])-neutral[g])))
    audit.append(dict(name=p['name'],minimum_area_ratio=minratio,fixed_lower_body_max_delta=fixed,head_max_coordinate_deltas=head,issues=issues))
   print('DEMO GEOMETRY',stage,start+len(data['poses']),'/',len(poses),flush=True)
 put(T/'demo-geometry.json',dict(poses=len(audit),canonical_geometry_groups=len(chosen),inverted=sum(i['inverted'] for p in audit for i in p['issues']),degenerate=sum(i['degenerate'] for p in audit for i in p['issues']),lower_body_max_delta=max(p['fixed_lower_body_max_delta'] for p in audit),rows=audit))
asyncio.run(geometry())
font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',30);imgs={}
for p in poses:
 f=root/(p['name']+'.png');canvas=Image.open(REPO/'reviews/background-v2/bg-livingroom-v2.png').convert('RGBA');d=ImageDraw.Draw(canvas);canvas.alpha_composite(Image.open(f).convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));d.text((40,32),f'MODEL ROUND 2 / STEP {stage}',font=font,fill='white');vals={k:round(v,3) for k,v in p['parameters'].items() if k.startswith('ExTorso') or k=='ExShoulderShrug'};d.text((40,80),str(vals),font=font,fill='#D5B17D');out=V/(p['name']+'.png');canvas.convert('RGB').save(out);imgs[p['name']]=out
FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();path=V/('trunk-demo-18sec-1080p.mp4' if stage.startswith('2') else 'shrug-demo-9sec-1080p.mp4');lines=['ffconcat version 1.0']
for r in timeline[:-1]:lines.extend(["file '"+imgs[r['pose']].as_posix()+"'",'option framerate 30','duration 0.033333333333'])
lines.extend(["file '"+imgs[timeline[-2]['pose']].as_posix()+"'",'option framerate 30']);playlist=T/'demo.ffconcat';playlist.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-vf','fps=30','-frames:v',str(len(timeline)-1),'-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],check=True)
frames=[];count=0;c=av.open(str(path));st=c.streams.video[0]
for fr in c.decode(video=0):
 if count%15==0:frames.append((count,fr.to_image().crop((440,20,1480,1060)).resize((320,320))))
 count+=1
assert count==len(timeline)-1
sheet=Image.new('RGB',(320*6,345*((len(frames)+5)//6)),'#201C18');d=ImageDraw.Draw(sheet)
for i,(n,im) in enumerate(frames):x=i%6*320;y=i//6*345;sheet.paste(im,(x,y));d.text((x+5,y+321),f'F{n} / {n/30:.2f}s',fill='white')
sheet.save(V/'encoded-contact.png')
extras=[p for p in poses if not p['name'].startswith('p_')];sheet=Image.new('RGB',(360*4,390*((len(extras)+3)//4)),'#201C18');d=ImageDraw.Draw(sheet)
for i,p in enumerate(extras):x=i%4*360;y=i//4*390;im=composite(Image.open(root/(p['name']+'.png'))).resize((360,360));sheet.paste(im,(x,y));d.text((x+5,y+363),p['name'],fill='white');composite(Image.open(root/(p['name']+'.png'))).save(V/(p['name']+'.png'))
sheet.save(V/'key-pose-contact.png');put(T/'demo-video-verification.json',dict(frames_decoded=count,width=st.width,height=st.height,fps=str(st.average_rate),duration=count/30,audio_streams=len(c.streams.audio),sha256=sha(path)))
print('DEMO VIDEO VERIFIED',stage,count,flush=True)
