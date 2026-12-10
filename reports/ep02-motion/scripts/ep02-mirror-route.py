exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import shutil
B=Path(r'C:\live2d-test\ep02-motion');OUT=REPO/'reports/ep02-motion/03-mirror-route';OUT.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',16);contact=Image.new('RGB',(4*460,490*2),'#F7F3E9');d=ImageDraw.Draw(contact);rows=[]
for i,(section,side,axis,value) in enumerate([('neck-turn','right','ParamAngleX',-24),('neck-turn','left','ParamAngleX',24),('neck-tilt','right','ParamAngleZ',-10),('neck-tilt','left','ParamAngleZ',10)]):
 source=B/section/('mirror-'+side+'.png');im=Image.open(source);shutil.copy2(source,OUT/f'{section}-{side}-main.png');window=im.crop((740,90,1190,540)).resize((460,460),Image.Resampling.LANCZOS);window.save(OUT/f'{section}-{side}-window.png');contact.paste(window,(i*460,0));d.text((i*460+3,462),f'{section} {side}: {axis}={value}',font=font,fill='#203020');rows.append(dict(section=section,voice_side=side,parameter=axis,value=value,source=str(source),body_flip_count=1,window_additional_flip_count=0,crop=[740,90,1190,540]))
for i,(section,f) in enumerate([('neck-turn',299),('neck-turn',300),('neck-tilt',299),('neck-tilt',300)]):
 source=B/section/f'encoded-f{f:04d}.png';im=Image.open(source);window=im.crop((740,90,1190,540)).resize((460,460),Image.Resampling.LANCZOS);window.save(OUT/f'{section}-boundary-f{f:04d}-window.png');contact.paste(window,(i*460,490));d.text((i*460+3,952),f'{section} R->L boundary f{f}',font=font,fill='#203020')
contact.save(OUT/'route-contact.jpg',quality=96);put(OUT/'route.json',rows)
(OUT/'report.md').write_text('''# 工程3：鏡映し経路

既出の代表画像と完成MP4の境界抽出を再利用。追加のCubismレンダなし。[左右・切替点の窓素材](route-contact.jpg)。人物モデルの透過RGBAを1回だけ水平反転し、その後に背景v2.1-bへ合成。背景画像自体は反転しない。人物と一体のイスもこのモデル単位で反転する（左右協議review-codex.mdで示した経路）。足の高さ・イスと人物の前後関係は同じ単位で保持。

声の右：ParamAngleX=-24（向ける）またはParamAngleZ=-10（倒す）→反転後は画面右。声の左は逆符号。赤バンドはキャラ原本の右腕を示し、反転後は画面右に来る。[経路記録](route.json)。窓は反転・背景合成後の本体から同じ矩形を切り出し、窓の中を再反転しない。

左右の最初のピークと、f299/300の右→左切替点を代表画像で確認。台詞との対応は確定稿の左右語による割当で、TTS音声を合成・再生した検査ではない。矢印・パネル・字幕は最終指示どおり組み立て側が付けるため、実際の矢印との一致は組み立て後の確認項目。窓の出入り時刻も組み立て側の最終時刻表に合わせる。この工程で本番の窓・矢印・テロップを新規制作したとは扱わない。
''',encoding='utf-8',newline='\n')
print('MIRROR ROUTE READY',OUT,flush=True)
