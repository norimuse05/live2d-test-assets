exec(open('tmp/ep04-common.py',encoding='utf-8').read())
FIRST=B;B=Path(r'C:\live2d-test\ep04-trial-step2');OUT=REPO/'reports/ep04-trial/step2';U='908fcbd9b6f14cb7b9c448e471c25d1c'
def sheet2(images,path,cols=4):
 w,h=400,340;out=Image.new('RGB',(cols*w,((len(images)+cols-1)//cols)*h),'#F7F3E9');font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',11);d=ImageDraw.Draw(out)
 for i,(label,im) in enumerate(images):
  out.paste(composite(im,'#F7F3E9').crop((285,240,745,550)).resize((400,270)),(i%cols*w,i//cols*h));d.text((i%cols*w+2,i//cols*h+275),label,font=font,fill='#203020')
 out.save(path)
