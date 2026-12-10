exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
FIRST=STEP3
exec(open('tmp/ep04-s2-media.py',encoding='utf-8').read().split('\n',1)[1])
# Keep the diagnostic crops at their actual aspect ratio.
font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',16);ids=list(range(0,271,10));out=Image.new('RGB',(1920,((len(ids)+2)//3)*210),'#F7F3E9');d=ImageDraw.Draw(out)
for i,f in enumerate(ids):
 for j,old in enumerate([True,False]):out.paste(frame(f,old).crop((770,260,1150,470)).resize((320,177)),(i%3*640+j*320,i//3*210))
 d.text((i%3*640+4,i//3*210+179),f'f{f:04d} STEP3 | STEP4  shoulder={read(B/"poses.json")[f]["parameters"]["ExShoulderShrug"]}',font=font,fill='#203020')
out.save(ev/'every10frames-shoulder-before-after.jpg',quality=95)
selected=set(range(78,93))|set(range(178,193));decoded={}
for kind in ['1080p','shorts']:
 for old in [True,False]:
  path=(STEP3 if old else B)/'video'/f'stretch-retrial-9s-{kind}.mp4';container=av.open(str(path));frames={}
  for i,f in enumerate(container.decode(video=0)):
   if i in selected:
    im=f.to_image();box=(770,260,1150,470) if kind=='1080p' else (202,462,878,836);frames[i]=im.crop(box).resize((320,177),Image.Resampling.LANCZOS)
  container.close();assert len(frames)==30;decoded[(kind,old)]=frames
 for label,fs in [('raise',list(range(78,93))),('return',list(range(178,193)))]:
  out=Image.new('RGB',(1920,1050),'#F7F3E9');d=ImageDraw.Draw(out)
  for i,f in enumerate(fs):
   for j,old in enumerate([True,False]):out.paste(decoded[(kind,old)][f],(i%3*640+j*320,i//3*210))
   d.text((i%3*640+3,i//3*210+179),f'f{f:04d} STEP3 | STEP4 ({kind})',font=font,fill='#203020')
  out.save(ev/f'band-{label}-everyframe-{kind}.jpg',quality=96)
poses=read(B/'poses.json');plot=Image.new('RGB',(1000,370),'white');d=ImageDraw.Draw(plot);left,top,right,bottom=70,35,960,300;d.line([(left,top),(left,bottom),(right,bottom)],fill='#203020',width=2)
for sec in range(10):
 x=left+(right-left)*sec/9;d.line([(x,bottom),(x,bottom+5)],fill='#203020');d.text((x-5,bottom+8),str(sec),font=font,fill='#203020')
for val in [0,.25,.5,.75,1]:
 y=bottom-(bottom-top)*val;d.line([(left,y),(right,y)],fill='#DDDDDD');d.text((10,y-8),str(val),font=font,fill='#203020')
for pid,color,scale in [('ExArmRaiseR','#5468BB',30),('ExShoulderShrug','#309050',1)]:
 points=[(left+(right-left)*i/270,bottom-(bottom-top)*r['parameters'][pid]/scale) for i,r in enumerate(poses)];d.line(points,fill=color,width=3)
d.text((130,5),'ExArmRaise / 30',font=font,fill='#5468BB');d.text((430,5),'ExShoulderShrug (0..0.4)',font=font,fill='#309050');d.text((760,338),'time (seconds)',font=font,fill='#203020');plot.save(ev/'parameter-curves.png')
print('BOUNDARY CONTACTS COMPLETE',flush=True)
