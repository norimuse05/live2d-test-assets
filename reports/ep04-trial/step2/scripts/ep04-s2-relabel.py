exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
ROOT=B;B=B/'final';ix=read(B/'render-index.json');fm=read(B/'frame-map.json')['stretch'];oldix=read(FIRST/'render-index.json');oldfm=read(FIRST/'frame-map.json')['stretch'];font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',17)
for f in [0,45,90,105,120,150,165,180,225,270]:
 out=Image.new('RGB',(1440,667),'#F7F3E9');d=ImageDraw.Draw(out)
 for j,old in enumerate([True,False]):
  im=full(Image.open(oldix[oldfm[f]] if old else ix[fm[f]]));out.paste(im.crop((700,40,1220,500)).resize((720,637)),(j*720,30));d.text((j*720+5,5),('修正前' if old else '再試用（最終候補）')+f' f{f:04d} / {f/30:.3f}s',font=font,fill='#203020')
 out.save(B/'evidence'/f'compare-f{f:04d}.png')
