exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import shutil
B=Path(r'C:\live2d-test\ep02-motion');T=B/'shrug';OUT=REPO/'reports/ep02-motion/04-shrug';U=read(B/'state.json')['document_uid'];BASE=read(B/'neck-turn/static-poses.json')[2]['parameters'];SOURCE_TIMELINE=Path(r'C:\live2d-test\model-round2\stage3i\demo-timeline.json')
def source_q(t):
 rs=read(SOURCE_TIMELINE);f=min(len(rs)-1,max(0,t*30));i=int(f);j=min(i+1,len(rs)-1);return rs[i]['parameters']['ExShoulderShrug']*(1-f+i)+rs[j]['parameters']['ExShoulderShrug']*(f-i)
async def main():
 T.mkdir(exist_ok=True);planned={};unique={};maps={};counts={'normal':8,'hold':6};timelines={}
 for name,n in counts.items():
  unit=[]
  for f in range(181):
   t=f/30
   if name=='normal':tau=t/2
   else:tau=t/2 if t<2 else 1 if t<=3 else 1+(t-3)/3
   p=dict(BASE,ExShoulderShrug=round(source_q(tau),3));unit.append(dict(name=f'f{f:04d}',parameters=p))
  planned[name]=unit;maps[name]=[]
  for row in unit:
   key='p_'+digest(row['parameters'])[:24];unique[key]=dict(name=key,parameters=row['parameters']);maps[name].append(key)
  timelines[name]=[dict(name=f'f{f:04d}',parameters=dict(unit[f%180]['parameters'])) for f in range(n*180)]+[dict(name=f'f{n*180:04d}',parameters=dict(unit[-1]['parameters']))]
 put(T/'poses.json',planned);put(T/'unique-poses.json',list(unique.values()));put(T/'frame-map.json',maps);put(T/'full-poses.json',timelines)
 async with m.client() as s:
  definitions=[]
  # Read only: existing shoulder definitions must stay unchanged.
  for g in ['b101b7db-96d2-49b0-8885-4ff8f38e7a82']:
   obj=await raw(s,'object',dict(document_uid=U,object_guid=g));old=read(B/'rig-reference'/(g+'.json'));assert obj==old;definitions.append(dict(guid=g,unchanged=True,sha256=digest(obj)))
  put(T/'shoulder-preservation.json',definitions)
  for name,rows in timelines.items():
   n=len(rows)-1;anim=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep02_shrug_'+name,fps=30,duration_frames=n));aid=anim['document_uid'];track=anim['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL'}
   await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=track,parameter_id=k,keys=[dict(frame=f,value=r['parameters'][k],interpolation='step' if k in step else 'linear') for f,r in enumerate(rows[:-1])]) for k in BASE]));await m.call(s,'edit_animation_scene',dict(document_uid=aid,patch=dict(duration_frames=n,loop=False,fade_in_seconds=0,fade_out_seconds=0)));await m.call(s,'edit_animation_tracks',dict(document_uid=aid,action='update',track_guid=track,duration_frames=n,start_frame=0,internal_offset=0));err=0
   for k in BASE:
    got=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id=k,frames=list(range(n))))
    for v in got['samples']:err=max(err,abs(v['value']-rows[v['frame']]['parameters'][k]))
   assert err<1e-6;await m.call(s,'save_as_new',dict(document_uid=aid,path=str(T/('shrug-'+name+'.can3'))));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=str(T/('shrug-'+name+'.motion3.json'))));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(T/(name+'-verification.json'),dict(repetitions=counts[name],period=6,seconds=n/30,native_readback_max_error=err,source=str(SOURCE_TIMELINE),phase_seconds=[2,0,2,2] if name=='normal' else [2,1,3,0],phase_labels=['up','hold','down','rest']))
  ps=[dict(name='q'+str(q).replace('.','_'),parameters=dict(BASE,ExShoulderShrug=q)) for q in [0,.5,1]];await render(s,U,T/'static',ps,1024);await m.call(s,'release_renderers',dict(document_uid=U));put(T/'static-poses.json',ps)
 code=Path('tmp/mr2-demo-audit.py').read_text(encoding='utf-8');body=code[code.index('def area('):code.index('asyncio.run(geometry())')];env=dict(globals());env.update(stage='ep02-shrug',O=B,E=B/'audit-input',T=T,U=U,poses=list(unique.values()));exec(body,env);await env['geometry']()
 font=ImageFont.truetype(r'C:\Windows\Fonts\meiryo.ttc',18);out=Image.new('RGB',(3*500,530),'#F7F3E9');d=ImageDraw.Draw(out)
 for i,p in enumerate(ps):
  im=full(Image.open(T/'static'/(p['name']+'.png')).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT));out.paste(im.crop((710,130,1210,630)),(i*500,0));d.text((i*500+3,503),f"ExShoulderShrug={p['parameters']['ExShoulderShrug']}",font=font,fill='#203020')
 out.save(T/'static-contact.png');result=read(T/'demo-geometry.json');OUT.mkdir(parents=True,exist_ok=True)
 for name in ['static-contact.png','static-poses.json','demo-geometry.json','normal-verification.json','hold-verification.json','shoulder-preservation.json','shrug-normal.can3','shrug-normal.motion3.json','shrug-hold.can3','shrug-hold.motion3.json']:shutil.copy2(T/name,OUT/name)
 (OUT/'report.md').write_text(f'''# 工程4a：既存肩すくめの回帰確認

R6/R7の既存肩すくめをそのまま使用。定義一致を読み戻しで確認し、メッシュ・キー形状・素材を変更していない。[定義保持](shoulder-preservation.json)。R6の既存3秒周期のカーブを時間変換し、通常版は6秒（上げ2・下げ2・休止2）×8回、保持版は6秒（上げ2・保持1・下げ3）×6回。保持版の反復数は新着timetable-addendum.mdのユーザー決定を反映。全尺組み立て・音声の再タイミングは担当外。

[中立／中間／最大の代表画像](static-contact.png)。Native CAN3/motion3は通常48秒・保持36秒を保存し、全フレームの読み戻し差0。既存のgeometry関数を再利用した{len(unique)}姿勢の回帰で符号反転候補{result['inverted']}・縮退候補{result['degenerate']}。[検査結果](demo-geometry.json)。本項目最終の確認動画は各カーブ1周期6秒だけを1回ずつ出力し、全反復の再レンダは行わない。

R6由来の肩上昇量や首元の形は据え置きで、新しい改善を加えたという報告ではない。最終の上限保持の見え方・動きの判別は実表示を見てユーザーが判断する。
''',encoding='utf-8',newline='\n')
 if result['inverted'] or result['degenerate']:raise RuntimeError('Stop before video: geometry candidates')
 print('SHRUG STATIC READY',len(unique),result['inverted'],result['degenerate'],flush=True)
asyncio.run(main())
