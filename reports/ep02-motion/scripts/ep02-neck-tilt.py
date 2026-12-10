exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import shutil
B=Path(r'C:\live2d-test\ep02-motion');T=B/'neck-tilt';OUT=REPO/'reports/ep02-motion/02-neck-tilt';U=read(B/'state.json')['document_uid'];BASE=read(T/'static-poses.json')[2]['parameters']
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
async def main():
 rows=[]
 for f in range(1201):
  cycle=min(3,f//300);q=min(10,(f-cycle*300)/30);weight=smooth(q/3) if q<3 else 1 if q<=7 else 1-smooth((q-7)/3);p=dict(BASE,ParamAngleX=0,ParamAngleY=0,ParamAngleZ=round([-1,1,-1,1][cycle]*10*weight,3));rows.append(dict(name=f'f{f:04d}',parameters=p))
 put(T/'poses.json',rows);unique={};mapping=[]
 for p in rows:
  key='p_'+digest(p['parameters'])[:24];unique[key]=dict(name=key,parameters=p['parameters']);mapping.append(key)
 put(T/'unique-poses.json',list(unique.values()));put(T/'frame-map.json',mapping)
 async with m.client() as s:
  anim=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep02_neck_tilt_3_4_3_RLRL',fps=30,duration_frames=1200));aid=anim['document_uid'];track=anim['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL'}
  await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=[dict(track_guid=track,parameter_id=k,keys=[dict(frame=f,value=r['parameters'][k],interpolation='step' if k in step else 'linear') for f,r in enumerate(rows[:1200])]) for k in BASE]));await m.call(s,'edit_animation_scene',dict(document_uid=aid,patch=dict(duration_frames=1200,loop=False,fade_in_seconds=0,fade_out_seconds=0)));await m.call(s,'edit_animation_tracks',dict(document_uid=aid,action='update',track_guid=track,duration_frames=1200,start_frame=0,internal_offset=0));err=0
  for k in BASE:
   data=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=track,parameter_id=k,frames=list(range(1200))))
   for v in data['samples']:err=max(err,abs(v['value']-rows[v['frame']]['parameters'][k]))
  assert err<1e-6,err
  await m.call(s,'save_as_new',dict(document_uid=aid,path=str(T/'neck-tilt-40s.can3')));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=track,path=str(T/'neck-tilt-40s.motion3.json')));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20));put(T/'native-verification.json',dict(frames=1200,seconds=40,native_readback_max_error=err,Meta=read(T/'neck-tilt-40s.motion3.json')['Meta'],events=[dict(side=side,tilt=[i*10,i*10+3],hold=[i*10+3,i*10+7],return_=[i*10+7,i*10+10]) for i,side in enumerate(['right','left','right','left'])],ParamAngleZ_range=[-10,10],ParamAngleX=0,ParamAngleY=0,shoulder_controls=0))
 print('NECK TILT MOTION SAVED',len(unique),err,flush=True)
 code=Path('tmp/mr2-demo-audit.py').read_text(encoding='utf-8');body=code[code.index('def area('):code.index('asyncio.run(geometry())')];env=dict(globals());env.update(stage='ep02-neck-tilt',O=B,E=B/'audit-input',T=T,U=U,poses=list(unique.values()));exec(body,env);await env['geometry']()
 result=read(T/'demo-geometry.json');print('NECK TILT GEOMETRY',result['inverted'],result['degenerate'],flush=True)
 OUT.mkdir(parents=True,exist_ok=True)
 for name in ['static-contact.png','static-poses.json','implementation.json','demo-geometry.json','native-verification.json','neck-tilt-40s.can3','neck-tilt-40s.motion3.json','poses.json','head-warp-before.json']:shutil.copy2(T/name,OUT/name)
 shutil.copy2(B/'secchan_ep02_step02_neck_tilt.cmo3',OUT/'secchan_ep02_step02_neck_tilt.cmo3')
 (OUT/'report.md').write_text(f'''# 工程2a：首「横に倒す」静止画・数値確認

既存ParamAngleZを±10で評価したところ、顔・髪・眼鏡・首の変位が0だったため、既存資産のモーション流用だけでは側屈が出なかった。**既存の頭部ワープへZ=-10/0/10のキーを追加**した。新規パラメータ、素材・テクスチャ変更なし。頭部ワープの下端を固定し、首元へ段階的に影響を弱める。顔・髪・眼鏡は同じワープに追随し、肩・体幹は正面を保つ。[実装記録](implementation.json)。R7原本ではなく[別名保存したモデル](secchan_ep02_step02_neck_tilt.cmo3)に実装。

[代表画像](static-contact.png)。左右各2回、1回10秒（3秒倒す・4秒保持・3秒戻す）。ParamAngleX/Yは0で、回旋と側屈を同時に動かさない。声の右は元画像でZ=-10、人物だけ反転後に画面右へ倒れる。手は太もも上の既存中立姿勢。

Native読み戻し差{err}。既存mr2-demo-audit.pyのgeometry関数をそのまま再利用し、全1201サンプルに出現する{len(unique)}姿勢を評価。符号反転候補{result['inverted']}、縮退候補{result['degenerate']}。数値の候補検査と最終の視聴判断は分ける。[検査結果](demo-geometry.json)。動画は静止画を確認してから、この項目の最終確認として1回だけ出力する。
''',encoding='utf-8',newline='\n')
 if result['inverted'] or result['degenerate']:raise RuntimeError('Geometry issue; stop before video')
 print('NECK TILT STATIC REPORT READY',flush=True)
asyncio.run(main())
