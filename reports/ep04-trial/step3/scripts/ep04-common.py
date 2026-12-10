exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
B=Path(r'C:\live2d-test\ep04-trial');OUT=REPO/'reports/ep04-trial'
U='b284fafceca547e3819186175ea03a93'
SOURCE=REPO/'reports/model-round2/final-A-R7/secchan_round2_R7.cmo3'
BG=REPO/'refs/background/bg-livingroom-v2.1-b.png'
def full(im):
 bg=Image.open(BG).convert('RGBA');bg.alpha_composite(im.convert('RGBA').resize((1019,1019),Image.Resampling.LANCZOS),(450,30));return bg.convert('RGB')
def sheet(poses,folder,path,columns=4,side=384):
 h=side+28;out=Image.new('RGB',(columns*side,((len(poses)+columns-1)//columns)*h),'#F7F3E9');d=ImageDraw.Draw(out);font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',13)
 for i,p in enumerate(poses):
  im=full(Image.open(folder/(p['name']+'.png')));out.paste(im.resize((side,round(side*1080/1920))),(i%columns*side,i//columns*h));d.text((i%columns*side+3,i//columns*h+round(side*1080/1920)+3),p['name'],fill='#203020',font=font)
 out.save(path)
