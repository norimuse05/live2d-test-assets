exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import shutil
B=Path(r'C:\live2d-test\ep02-motion');OUT=REPO/'reports/ep02-motion/01-neck-turn';U=read(B/'state.json')['document_uid'];T=B/'neck-turn';BASE=read(T/'static-poses.json')[2]['parameters']
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
async def main():
 rows=[]
 for f in range(1201):
  cycle=min(3,f//300);q=min(10,(f-cycle*300)/30);sign=[-1,1,-1,1][cycle];weight=smooth(q/3) if q<3 else 1 if q<=7 else 1-smooth((q-7)/3);p=dict(BASE,ParamAngleX=round(sign*24*weight,3));rows.append(dict(name=f'f{f:04d}',parameters=p))
 put(T/'poses.json',rows);unique={};mapping=[]
 for p in rows:
  key='p_'+digest(p['parameters'])[:24];unique[key]=dict(name=key,parameters=p['parameters']);mapping.append(key)
 put(T/'unique-poses.json',list(unique.values()));put(T/'frame-map.json',mapping)
 async with m.client() as s:
  inv=read(B/'inventory.json');available={p['id'] for p in inv['parameters']}
  # Reuse existing native scene/key/readback/export sequence.
  anim=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep02_neck_turn_3_4_3_RLRL',fps=30,duration_frames=1200));aid=anim['document_uid'];track=anim['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL'}
  edits=[dict(track_guid=track,parameter_id=k,keys=[dict(frame=f,value=r['parameters'][k],interpolation='step' if k in step else 'linear') for f,r in enumerate(rows[:1200])]) for k in BASE if k in available]
  await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=edits));await m.call(s,'edit_animation_scene',dict(document_uid=aid,patch=dict(duration_frames=1200,loop=False,fade_in_seconds=0,fade_out_seconds=0)));await m.call(s,'edit_animation_tracks',dict(document_uid=aid,action='update',track_guid=track,duration_frames=1200,start_frame=0,internal_offset=0));err=0
  for k in BASE:
   if k not in available:continue
   data=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id=k,frames=list(range(1200))))
   for v in data['samples']:err=max(err,abs(v['value']-rows[v['frame']]['parameters'][k]))
  assert err<1e-6,err
  await m.call(s,'save_as_new',dict(document_uid=aid,path=str(T/'neck-turn-40s.can3')));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=str(T/'neck-turn-40s.motion3.json')));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(T/'native-verification.json',dict(frames=1200,seconds=40,native_readback_max_error=err,Meta=read(T/'neck-turn-40s.motion3.json')['Meta'],events=[dict(side=side,turn=[i*10,i*10+3],hold=[i*10+3,i*10+7],return_=[i*10+7,i*10+10]) for i,side in enumerate(['right','left','right','left'])],amplitude=24,source_ep01_amplitude=24,shoulder_controls=0,ParamAngleY=0,ParamAngleZ=0))
 print('NECK TURN MOTION SAVED',len(unique),err,flush=True)
 # Execute existing mr2-demo-audit.geometry unchanged with new input paths.
 audit_source=Path('tmp/mr2-demo-audit.py').read_text(encoding='utf-8');body=audit_source[audit_source.index('def area('):audit_source.index('asyncio.run(geometry())')]
 env=dict(globals());env.update(stage='ep02-neck-turn',O=B,E=B/'audit-input',T=T,U=U,poses=list(unique.values()));exec(body,env);await env['geometry']()
 summary=read(T/'demo-geometry.json');print('NECK TURN GEOMETRY',summary['inverted'],summary['degenerate'],flush=True)
 OUT.mkdir(parents=True,exist_ok=True)
 for name in ['static-contact.png','static-poses.json','demo-geometry.json','native-verification.json','neck-turn-40s.can3','neck-turn-40s.motion3.json','poses.json']:shutil.copy2(T/name,OUT/name)
 (OUT/'report.md').write_text('''# 工程1a：首「横に向ける」静止画・数値確認

05:44の送付OK付き第2本目発注で再開。R7を別名コピーし既存ParamAngleXを使用。振幅は第1本目の±24の範囲内、後屈・側屈・体幹回旋・肩すくめは0。人物レイヤーのみ反転、背景v2.1-bは固定。声の「右」は元画像でX=-24、人物反転後に画面右へ向く。ParamAngleXにはR/L別IDがないため符号で対応する。

[代表画像](static-contact.png)。右→左→右→左、各3秒で向く・4秒停止・3秒で戻る。40秒1200フレームのNative CAN3・motion3を保存。全フレームのNative読み戻し差0。[タイミングと値](native-verification.json)。TTS未着なのでこれは動作40秒のみで、52秒枠の導入・締めは組み立て側の時刻表待ち。

符号反転検査は既存mr2-demo-audit.pyのgeometry関数を変更せず、新モデルの全可視ArtMeshのトポロジーと重複除去した姿勢を入力して実行。新しい検品ツールは開発していない。[検査結果](demo-geometry.json)。動画は静止画・数値を確認後、項目最終確認として1回だけ出力する。最終合否はユーザーの視聴による。
''',encoding='utf-8',newline='\n')
 if summary['inverted'] or summary['degenerate']:raise RuntimeError('Geometry issue; stop before video')
 print('NECK TURN STATIC REPORT READY',flush=True)
asyncio.run(main())
