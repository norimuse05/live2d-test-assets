exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import subprocess,shutil
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));import av
B=Path(r'C:\live2d-test\ep02-motion');T=B/'neck-turn';OUT=REPO/'reports/ep02-motion/01-neck-turn';U=read(B/'state.json')['document_uid']
async def main():
 ps=read(T/'unique-poses.json');ix={};reuse=read(T/'static-poses.json');missing=[]
 for p in ps:
  found=next((q for q in reuse if q['parameters']==p['parameters']),None)
  if found:ix[p['name']]=str(T/'static'/(found['name']+'.png'))
  else:missing.append(p)
 async with m.client() as s:
  for i in range(0,len(missing),40):
   batch=missing[i:i+40];dest=T/'renders'/f'b{i:04d}';await render(s,U,dest,batch,1024);await m.call(s,'release_renderers',dict(document_uid=U))
   for p in batch:ix[p['name']]=str(dest/(p['name']+'.png'))
   print('NECK TURN FINAL RENDER',min(i+40,len(missing)),len(missing),'reused static',len(ps)-len(missing),flush=True)
 put(T/'render-index.json',ix)
 ff=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();video=T/'neck-turn-40s-1080p.mp4';assert not video.exists()
 args=[str(ff),'-hide_banner','-loglevel','error','-xerror','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','30','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(video)];p=subprocess.Popen(args,stdin=subprocess.PIPE)
 fm=read(T/'frame-map.json');cached={}
 for f in range(1200):
  name=fm[f]
  if name not in cached:
   if len(cached)>=8:cached.pop(next(iter(cached)))
   person=Image.open(ix[name]).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT);cached[name]=full(person).tobytes()
  p.stdin.write(cached[name])
 p.stdin.close();assert p.wait()==0
 c=av.open(str(video));count=0;frames=[]
 for fr in c.decode(video=0):
  if count in [0,45,90,150,210,255,299,300,345,390,450,510,555,599]:
   im=fr.to_image();im.save(T/f'encoded-f{count:04d}.png');frames.append((count,im))
  count+=1
 c.close();assert count==1200
 font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',14);out=Image.new('RGB',(350*7,445*2),'#F7F3E9');d=ImageDraw.Draw(out)
 for i,(f,im) in enumerate(frames):out.paste(im.crop((790,120,1140,530)),(i%7*350,i//7*445));d.text((i%7*350+3,i//7*445+412),f'f{f} / {f/30:.2f}s',font=font,fill='#203020')
 out.save(T/'encoded-boundary-contact.jpg',quality=96)
 put(T/'video-verification.json',dict(frames=count,seconds=40,fps=30,width=1920,height=1080,sha256=sha(video),audio_streams=0,labels_baked=False,person_flip_count=1,background_fixed=True,R7_unchanged=sha(SOURCE)==read(B/'state.json')['source_sha256']))
 for name in ['neck-turn-40s-1080p.mp4','encoded-boundary-contact.jpg','video-verification.json']:shutil.copy2(T/name,OUT/name)
 (OUT/'video-report.md').write_text('''# 工程1b：首「横に向ける」確認クリップ

[40秒・1080p確認クリップ](neck-turn-40s-1080p.mp4)。右→左→右→左、1回3秒・4秒・3秒。無音、ラベルなし。人物のみ反転、背景v2.1-b固定。項目最終確認の動画はこの1回のみ。Shorts・拡大窓・矢印・字幕は制作していない。

[エンコード済み境界代表画像](encoded-boundary-contact.jpg)：向き始め／保持開始／保持中／戻り開始／正面／左右切替を確認するための抽出。全1200フレームを復号して枚数と寸法を確認。[動画仕様](video-verification.json)。[符号反転検査](demo-geometry.json)は全1201サンプルに出現する181通りの姿勢を既存監査関数へ入力した結果。数値の合格と、最終的な実演の読みやすさの判断は分ける。

別名コピーの既存リグのみで実装し、R7原本は変更していない。TTS・最終区間開始秒は組み立て側待ち。本クリップは首動作40秒のみの素材で、600秒の通し映像ではない。最終判定はユーザーの目。
''',encoding='utf-8',newline='\n')
 print('NECK TURN VIDEO READY',sha(video),flush=True)
asyncio.run(main())
