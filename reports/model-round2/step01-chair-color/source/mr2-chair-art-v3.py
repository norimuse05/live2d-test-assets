"""Render original, dimensioned vector chair artwork; no character/photo pixels are edited."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw
O=Path(r'C:\live2d-test\model-round2');A=O/'chair-art-v3';A.mkdir(exist_ok=True)
WOOD='#B9A17D';LIGHT='#CBB48F';SHADE='#9C8562';EDGE='#725332';GRAIN='#B38856'
class Vector:
 def __init__(self,size):self.size=size;self.im=Image.new('RGBA',(size[0]*3,size[1]*3));self.d=ImageDraw.Draw(self.im);self.svg=[]
 def path(self,cmd,fill,stroke=EDGE,width=3):
  pts=[];svg=[];cur=(0,0)
  for c in cmd:
   op=c[0];v=c[1:];svg.append(op+' '+ ' '.join(map(str,v)))
   if op=='M' or op=='L':cur=(v[0],v[1]);pts.append(cur)
   if op=='C':
    p0=cur;p1=v[:2];p2=v[2:4];p3=v[4:6]
    for i in range(1,33):
     t=i/32;pts.append(tuple((1-t)**3*p0[a]+3*(1-t)**2*t*p1[a]+3*(1-t)*t*t*p2[a]+t**3*p3[a] for a in [0,1]))
    cur=p3
  q=[(round(x*3),round(y*3)) for x,y in pts]
  if fill:self.d.polygon(q,fill=fill)
  if stroke:self.d.line(q+([q[0]] if fill else []),fill=stroke,width=round(width*3),joint='curve')
  self.svg.append(f'<path d="{" ".join(svg)}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')
 def save(self,name):
  im=self.im.resize(self.size,Image.Resampling.LANCZOS);box=im.getbbox();im.crop(box).save(A/(name+'.png'))
  (A/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.size[0]}" height="{self.size[1]}" viewBox="0 0 {self.size[0]} {self.size[1]}">'+''.join(self.svg)+'</svg>',encoding='utf-8')
  return dict(name=name,crop=list(box),png=str(A/(name+'.png')),svg=str(A/(name+'.svg')),affine=[1,0,0,1,box[0],box[1]])
manifest={}
# Front: seat top 1095; floor 1640. Ratio 545 / 45.5; back top seat-32.5*ratio.
s=545/45.5;cx=896;top=1095-32.5*s;bh=14.5*s;bw=48*s
v=Vector((1792,1792))
for sign in [-1,1]:
 x=cx+sign*218;v.path([('M',x-14,top+90),('L',x+14,top+90),('L',x+sign*8+15,1103),('L',x+sign*8-15,1103)],'#4A3828',WOOD,9)
 # Person-facing half of each post stays in shadow; exposed outside edge keeps the bright wooden rim.
 inner=-sign
 v.path([('M',x,top+89),('L',x+inner*19,top+89),('L',x+sign*8+inner*20,1104),('L',x+sign*8,1104)],'#4A3828',None,0)
 # The wrist crosses the exposed post at lap/seat-grip heights. Its cast shadow covers both post edges there.
 y0=890;y1=1080;c0=x+sign*8*(y0-(top+90))/(1103-(top+90));c1=x+sign*8*(y1-(top+90))/(1103-(top+90))
 v.path([('M',c0-19,y0),('L',c0+19,y0),('L',c1+20,y1),('L',c1-20,y1)],'#4A3828',None,0)
v.path([('M',cx-bw/2+31,top+10),('C',cx-170,top+2,cx-98,top+22,cx,top+18),('C',cx+110,top+13,cx+185,top-2,cx+bw/2-26,top+6),('C',cx+bw/2+7,top+10,cx+bw/2+3,top+bh-21,cx+bw/2-37,top+bh-6),('C',cx+125,top+bh+12,cx-148,top+bh+12,cx-bw/2+27,top+bh-7),('C',cx-bw/2-10,top+bh-17,cx-bw/2-10,top+23,cx-bw/2+31,top+10)],'#4A3828',WOOD,9)
back=v.save('yeswood_front_back')
v=Vector((1792,1792))
for sign in [-1,1]:
 x=cx+sign*205;v.path([('M',x-14,1103),('L',x+14,1103),('L',x+sign*20+12,1639),('L',x+sign*20-12,1639)],SHADE)
for sign in [-1,1]:
 x=cx+sign*239;foot=cx+sign*277;v.path([('M',x-17,1100),('L',x+17,1100),('L',foot+15,1640),('C',foot+4,1646,foot-7,1646,foot-15,1640),('L',x-17,1100)],WOOD)
 v.path([('M',x+sign*5,1120),('L',foot+sign*4,1625)],None,LIGHT,3)
legs=v.save('yeswood_front_legs')
v=Vector((1792,1792));w=42*s
v.path([('M',cx-w/2+23,1072),('C',cx-125,1056,cx+125,1056,cx+w/2-23,1072),('C',cx+w/2+9,1080,cx+w/2+10,1100,cx+w/2-14,1110),('C',cx+120,1124,cx-120,1124,cx-w/2+14,1110),('C',cx-w/2-10,1100,cx-w/2-9,1080,cx-w/2+23,1072)],SHADE)
v.path([('M',cx-w/2+22,1068),('C',cx-115,1050,cx+115,1050,cx+w/2-22,1068),('C',cx+w/2+5,1074,cx+w/2+5,1088,cx+w/2-17,1097),('C',cx+100,1110,cx-100,1110,cx-w/2+17,1097),('C',cx-w/2-5,1088,cx-w/2-5,1074,cx-w/2+22,1068)],LIGHT)
seat=v.save('yeswood_front_seat');manifest['front']=dict(size=[1792,1792],seat_y=1095,floor_y=1640,scale_px_per_cm=s,seat_width_cm=42,back_width_cm=48,back_height_cm=14.5,seat_to_back_top_cm=32.5,layers=[legs,back,seat])
# Right-side view facing left. Left model is drawn as the exact horizontal reflection.
s=485/45.5;seatY=1015;floor=1500;top=seatY-32.5*s
v=Vector((1536,1536))
v.path([('M',1141,top+35),('L',1170,top+39),('C',1169,800,1161,926,1149,1025),('L',1120,1025),('C',1132,900,1138,770,1141,top+35)],'#4A3828',WOOD,9)
v.path([('M',1148,top+4),('C',1173,top-3,1181,top+5,1179,top+26),('L',1167,top+151),('C',1163,top+165,1145,top+166,1138,top+150),('L',1141,top+24),('C',1141,top+13,1144,top+7,1148,top+4)],'#4A3828',WOOD,9)
v.path([('M',1136,top+26),('C',1130,800,1122,940,1115,1025),('L',1139,1025),('C',1150,900,1154,770,1155,top+26)],'#4A3828',None,0)
back=v.save('yeswood_right_back')
v=Vector((1536,1536))
for x0,x1,col in [(810,835,SHADE),(1140,1235,SHADE),(819,842,WOOD),(1157,1257,WOOD)]:
 v.path([('M',x0-15,1031),('L',x0+15,1031),('L',x1+13,1500),('C',x1+3,1505,x1-6,1505,x1-13,1500),('L',x0-15,1031)],col)
 v.path([('M',x0+4,1053),('L',x1+3,1480)],None,LIGHT,2)
legs=v.save('yeswood_right_legs')
v=Vector((1536,1536));x0=727;x1=x0+42*s
v.path([('M',x0+15,1006),('C',850,997,1055,998,x1-10,1005),('C',x1+10,1010,x1+6,1030,x1-6,1038),('L',x0+13,1038),('C',x0-7,1031,x0-8,1013,x0+15,1006)],SHADE)
v.path([('M',x0+15,1006),('C',850,997,1055,998,x1-10,1005),('L',x1-6,1024),('L',x0+13,1024)],WOOD,None,0)
v.path([('M',x0+15,1006),('C',850,997,1055,998,x1-10,1005)],None,LIGHT,5)
seat=v.save('yeswood_right_seat');manifest['right']=dict(size=[1536,1536],seat_y=seatY,floor_y=floor,scale_px_per_cm=s,seat_depth_cm=42,seat_to_back_top_cm=32.5,layers=[legs,back,seat])
layers=[]
for r in manifest['right']['layers']:
 im=Image.open(r['png']).convert('RGBA');box=r['crop'];whole=Image.new('RGBA',(1536,1536));whole.alpha_composite(im,(box[0],box[1]));whole=whole.transpose(Image.Transpose.FLIP_LEFT_RIGHT);b=whole.getbbox();name=r['name'].replace('right','left');path=A/(name+'.png');whole.crop(b).save(path);layers.append(dict(name=name,crop=list(b),png=str(path),affine=[1,0,0,1,b[0],b[1]],reflection_of=r['name']))
manifest['left']={**manifest['right'],'layers':layers,'reflection_axis_x':768}
(A/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
# Proof sheets are original vector assets, not photo edits.
sheet=Image.new('RGB',(1792*3,1792),'#503C28')
for i,k in enumerate(['front','right','left']):
 whole=Image.new('RGBA',manifest[k]['size'])
 for r in manifest[k]['layers']:whole.alpha_composite(Image.open(r['png']).convert('RGBA'),tuple(r['crop'][:2]))
 whole.thumbnail((1500,1600),Image.Resampling.LANCZOS);sheet.paste(whole,(i*1792+(1792-whole.width)//2,60),whole)
sheet.resize((1792,597),Image.Resampling.LANCZOS).save(A/'chair-three-views.png')
print('VECTOR CHAIR READY',A)
