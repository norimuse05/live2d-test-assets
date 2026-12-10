exec(open('tmp/ep04-s4-common.py',encoding='utf-8').read())
font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',16);out=Image.new('RGB',(1280,450),'#F7F3E9');d=ImageDraw.Draw(out)
for i,root in enumerate([STEP3,B]):
 ix=read(root/'render-index.json');fm=read(root/'frame-map.json')['stretch'];im=Image.open(ix[fm[120]]).convert('RGBA');bg=Image.new('RGBA',im.size,'white');dd=ImageDraw.Draw(bg)
 for y in range(0,1024,8):
  for x in range(0,1024,8):
   if (x//8+y//8)%2:dd.rectangle((x,y,x+7,y+7),fill='#B0B0B0')
 bg.alpha_composite(im);out.paste(bg.convert('RGB').crop((410,265,505,325)).resize((640,404),Image.Resampling.NEAREST),(i*640,35));d.text((i*640+5,5),'STEP'+str(3+i)+' f120, diagnostic crop',font=font,fill='#203020')
(B/'evidence').mkdir(exist_ok=True);out.save(B/'evidence/neck-joint-f0120-checker.png')
