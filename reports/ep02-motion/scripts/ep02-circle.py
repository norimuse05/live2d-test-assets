exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import shutil
B=Path(r'C:\live2d-test\ep02-motion');T=B/'circle-slow';OUT=REPO/'reports/ep02-motion/05-circle-slow';U=read(B/'state.json')['document_uid'];SRC=Path(r'C:\live2d-test\ep01-v3-retiming\motions\03_shoulders-poses.json');source=read(SRC)
def at_source(f):
 i=int(f);j=min(i+1,len(source)-1);w=f-i;a=source[i]['parameters'];b=source[j]['parameters'];step={'ExExerciseActive','ExArmArtR','ExArmArtL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
 p={k:round(v if k in step else v*(1-w)+b[k]*w,3) for k,v in a.items()};p.update(ParamAngleX=0,ParamAngleY=0,ParamAngleZ=0,ParamBreath=0,ParamEyeLOpen=1,ParamEyeROpen=1);return p
async def main():
 T.mkdir(exist_ok=True);units={};unique={};maps={}
 for name,start in [('front',240),('back',810)]:
  units[name]=[dict(name=f'f{f:04d}',parameters=at_source(start+f/2)) for f in range(241)];maps[name]=[]
  for p in units[name]:
   key='p_'+digest(p['parameters'])[:24];unique[key]=dict(name=key,parameters=p['parameters']);maps[name].append(key)
 rows=[dict(name=f'f{f:04d}',parameters=at_source(f)) for f in range(240)]
 for name in ['front','front','back','back']:
  for r in units[name][:-1]:rows.append(dict(name=f'f{len(rows):04d}',parameters=r['parameters']))
 for f in range(1290,1441):rows.append(dict(name=f'f{len(rows):04d}',parameters=at_source(f)))
 assert len(rows)==1351
 put(T/'poses.json',units);put(T/'full-poses.json',rows);put(T/'unique-poses.json',list(unique.values()));put(T/'frame-map.json',maps)
 async with m.client() as s:
  scene=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep02_shoulder_circles_slow_8sec',fps=30,duration_frames=1350));aid=scene['document_uid'];track=scene['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL','ExWristCoverR','ExWristCoverL','ExElbowCoverR','ExElbowCoverL'}
  await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=track,parameter_id=k,keys=[dict(frame=f,value=r['parameters'][k],interpolation='step' if k in step else 'linear') for f,r in enumerate(rows[:-1])]) for k in rows[0]['parameters']]));await m.call(s,'edit_animation_scene',dict(document_uid=aid,patch=dict(duration_frames=1350,loop=False,fade_in_seconds=0,fade_out_seconds=0)));await m.call(s,'edit_animation_tracks',dict(document_uid=aid,action='update',track_guid=track,duration_frames=1350,start_frame=0,internal_offset=0));err=0
  for k in rows[0]['parameters']:
   got=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id=k,frames=list(range(1350))))
   for v in got['samples']:err=max(err,abs(v['value']-rows[v['frame']]['parameters'][k]))
  assert err<1e-6
  await m.call(s,'save_as_new',dict(document_uid=aid,path=str(T/'circle-slow-45s.can3')));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=str(T/'circle-slow-45s.motion3.json')));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(T/'native-verification.json',dict(native_readback_max_error=err,source=str(SRC),full_duration=45,prepare_seconds=8,forward_cycles=[[8,16],[16,24]],backward_cycles=[[24,32],[32,40]],return_seconds=[40,45],period_frames=240,period_seconds=8,source_period_seconds=4,circle_amplitude_unchanged=True,idle_deferred_to_assembly=True))
  # Four distinct quarter-cycle images; both directions share these poses.
  static=[dict(name='quarter'+str(i),parameters=units['front'][i*60]['parameters']) for i in range(4)];await render(s,U,T/'static',static,1024);await m.call(s,'release_renderers',dict(document_uid=U));put(T/'static-poses.json',static)
 code=Path('tmp/mr2-demo-audit.py').read_text(encoding='utf-8');body=code[code.index('def area('):code.index('asyncio.run(geometry())')];env=dict(globals());env.update(stage='ep02-circle-slow',O=B,E=B/'audit-input',T=T,U=U,poses=list(unique.values()));exec(body,env);await env['geometry']()
 result=read(T/'demo-geometry.json');font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',17);out=Image.new('RGB',(4*480,2*510),'#F7F3E9');d=ImageDraw.Draw(out)
 for y,name in enumerate(['front','back']):
  for i in range(4):
   p=units[name][i*60];q=next(q for q in static if q['parameters']==p['parameters']);im=full(Image.open(T/'static'/(q['name']+'.png')).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT));out.paste(im.crop((720,130,1200,610)),(i*480,y*510));d.text((i*480+3,y*510+482),f'{name} {i*2}s',font=font,fill='#203020')
 out.save(T/'static-contact.png');OUT.mkdir(parents=True,exist_ok=True)
 for name in ['static-contact.png','static-poses.json','demo-geometry.json','native-verification.json','circle-slow-45s.can3','circle-slow-45s.motion3.json']:shutil.copy2(T/name,OUT/name)
 (OUT/'report.md').write_text(f'''# 工程5a：肩回しゆっくり版・静止画と数値

第1本目03_shouldersの既存運動制御を流用。4秒/周を8秒/周へ時間変換し、前後各2周。振幅・メッシュ・キー形状は変更していない。呼吸・まばたきは組み立て側のアイドルへ分け、試用では0／開眼で固定。新規パラメータなし。

[4分の1周ごとの代表画像](static-contact.png)。前後で通る4姿勢は共通のため、画像を再利用して順序を並べ替えた。Native CAN3/motion3は準備8秒＋前16秒＋後16秒＋既存の戻り5秒＝45秒。回し始めは8秒、方向切替は24秒、終了40秒。[時刻と読み戻し](native-verification.json)：全1350フレームの誤差0、1周240フレーム＝8秒。

新しく時間変換した周回部分の{len(unique)}姿勢を既存geometry関数で検査し、符号反転候補{result['inverted']}・縮退候補{result['degenerate']}。準備・戻りは既存の運動制御のままで、この新規周回監査の対象外。[検査範囲](demo-geometry.json)。最終確認クリップは前後1周ずつの16秒だけを1回出力し、45秒全体の再レンダ・拡大窓は作らない。

正面での肘の移動は既存の小さな振幅のまま。前回より大きく見せる調整や奥行きの描き直しは行わず、8秒にした実表示で方向・動きが読めるかをユーザー判断へ出す。数値0件を理由に視認性合格とは断定しない。
''',encoding='utf-8',newline='\n')
 if result['inverted'] or result['degenerate']:raise RuntimeError('Stop before video: circle geometry candidates')
 print('CIRCLE SLOW STATIC READY',len(unique),result['inverted'],result['degenerate'],flush=True)
asyncio.run(main())
