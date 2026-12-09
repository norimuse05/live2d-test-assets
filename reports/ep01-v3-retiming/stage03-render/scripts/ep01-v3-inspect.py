exec(open('tmp/mr2-common.py',encoding='utf-8').read())
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
T=Path(r'C:\live2d-test\ep01-v3-retiming');Q=T/'inspection';Q.mkdir(exist_ok=True);index=read(T/'motions/index.json');font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',16);records=[]
for s in index:
 if not s['events']:continue
 path=T/'video'/(s['name']+'.mp4')
 while True:
  try:
   c=av.open(str(path));ok=c.streams.video[0].frames==s['preview_frames'];c.close()
  except Exception:ok=False
  if ok:break
  time.sleep(1)
 selected=set();events=[e for e in s['events'] if e['repetition']==1]
 for e in events:
  start=round(e['local_onset']*30);end=round((e['local_onset']+e['period'])*30);selected.update(range(start,end+1,10));selected.add(min(end,s['preview_frames']-1))
 if s['name']=='09_heel_march':selected.update(round((e['local_onset']+.5)*30) for e in s['events'] if e['group']==2)
 tiles=[];c=av.open(str(path));maximum=max(selected)
 for i,fr in enumerate(c.decode(video=0)):
  if i in selected:tiles.append((i,fr.to_image().resize((320,180))))
  if i>=maximum:break
 c.close()
 cols=6;rows=(len(tiles)+cols-1)//cols;sheet=Image.new('RGB',(cols*320,rows*204),'#201C18');draw=ImageDraw.Draw(sheet)
 for j,(f,im) in enumerate(tiles):x=j%cols*320;y=j//cols*204;sheet.paste(im,(x,y));draw.text((x+4,y+182),f'F{f} / global {s["global_start"]+f/30:.3f}s',font=font,fill='white')
 dest=Q/(s['name']+'-cycle-samples.png');sheet.save(dest);records.append(dict(segment=s['name'],frames=[f for f,_ in tiles],image=dest.name));print('ENCODED CYCLE SAMPLES',s['name'],len(tiles),flush=True)
put(Q/'index.json',records)
