exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import subprocess,shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
B=Path(r'C:\live2d-test\ep02-motion');T=B/'shrug';OUT=REPO/'reports/ep02-motion/04-shrug';U=read(B/'state.json')['document_uid']
async def main():
 ps=read(T/'unique-poses.json');ix={};reuse=read(T/'static-poses.json');missing=[]
 for p in ps:
  q=next((q for q in reuse if q['parameters']==p['parameters']),None)
  if q:ix[p['name']]=str(T/'static'/(q['name']+'.png'))
  else:missing.append(p)
 async with m.client() as s:
  for i in range(0,len(missing),40):
   batch=missing[i:i+40];dest=T/'renders'/f'b{i:04d}';await render(s,U,dest,batch,1024);await m.call(s,'release_renderers',dict(document_uid=U))
   for p in batch:ix[p['name']]=str(dest/(p['name']+'.png'))
   print('SHRUG FINAL RENDER',min(i+40,len(missing)),len(missing),'static reused',len(ps)-len(missing),flush=True)
 put(T/'render-index.json',ix);fm=read(T/'frame-map.json');FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();media=[]
 for name in ['normal','hold']:
  path=T/(name+'-6s-1080p.mp4');assert not path.exists();proc=subprocess.Popen([str(FF),'-hide_banner','-loglevel','error','-xerror','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE);cached={}
  for f in range(180):
   key=fm[name][f]
   if key not in cached:
    if len(cached)>=8:cached.pop(next(iter(cached)))
    cached[key]=full(Image.open(ix[key]).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)).tobytes()
   proc.stdin.write(cached[key])
  proc.stdin.close();assert proc.wait()==0
  decoded=[];c=av.open(str(path));count=0
  for frame in c.decode(video=0):
   if count in [0,59,60,61,89,90,91,179]:decoded.append((count,frame.to_image()))
   count+=1
  c.close();assert count==180
  contact=Image.new('RGB',(4*450,2*480),'#F7F3E9');d=ImageDraw.Draw(contact);font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',16)
  for i,(f,im) in enumerate(decoded):contact.paste(im.crop((740,150,1190,600)),(i%4*450,i//4*480));d.text((i%4*450+3,i//4*480+452),f'{name} f{f} / {f/30:.3f}s',font=font,fill='#203020')
  contact.save(OUT/(name+'-encoded-boundaries.jpg'),quality=96);shutil.copy2(path,OUT/path.name);media.append(dict(variant=name,frames=count,seconds=6,width=1920,height=1080,sha256=sha(path),labels_baked=False,background_fixed=True,person_flips=1))
  print('SHRUG VIDEO',name,sha(path),flush=True)
 put(OUT/'video-verification.json',media)
 (OUT/'video-report.md').write_text('''# 工程4b：肩すくめ確認クリップ

[通常1周期6秒](normal-6s-1080p.mp4)／[保持1周期6秒](hold-6s-1080p.mp4)。1080p、無音、ラベルなし。背景固定、人物モデルを1回反転。全反復を再レンダせず、通常48秒・保持36秒のNativeモーションの各最初の1周期だけを確認用に出力した。

[通常の境界](normal-encoded-boundaries.jpg)／[保持の境界](hold-encoded-boundaries.jpg)。f59/60/61とf89/90/91で頂点・保持・戻りを確認する。上限で肩は上がり、首は短く見える。代表画像では袖・脇・襟元に新しい背景透けは見当たらないが、R6の首元の形をさらに磨いたという報告ではない。既存定義は不変。最終判定はユーザーの目。

各180フレームを全復号し、6秒を確認。[動画仕様](video-verification.json)。本体の既出静止画像を再利用し、追加描画は新しい途中姿勢だけ。同じ条件の別動画・Shorts・全尺は作っていない。検査は既存関数による符号反転候補と、ここに挙げた境界画像に限定した。
''',encoding='utf-8',newline='\n')
 print('SHRUG MEDIA COMPLETE',flush=True)
asyncio.run(main())
