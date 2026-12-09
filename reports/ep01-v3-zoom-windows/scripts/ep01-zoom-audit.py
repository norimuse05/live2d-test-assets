exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import shutil
OUT.mkdir(exist_ok=True);A=OUT/'stage02-audit';A.mkdir(exist_ok=True);idx={r['name']:r for r in read(T/'motions/index.json')};out=[];ranges=[]
controls={'02_neck':('ParamAngleX','ParamAngleY',24,9),'03_shoulders':('ExShoulderCircleX','ExShoulderCircleY',1,1),'04_wrists_grip':('ExWristRollR','ExWristPitchR',20,1)}
for scene in SCENES:
 src=read(T/'motions'/(scene+'-poses.json'));rows=read(Z/(scene+'-poses.json'));xp,yp,ax,ay=controls[scene]
 for pid in ['ParamAngleX','ParamAngleY','ExTorsoTwist','ExTorsoSideBend','ExShoulderShrug','ExTwistFaceDetail']:
  old=np.array([r['parameters'].get(pid,0) for r in src]);new=np.array([r['parameters'].get(pid,0) for r in rows]);assert np.array_equal(old,new)
  ranges.append(dict(scene=scene,parameter=pid,minimum=float(new.min()),maximum=float(new.max()),exactly_equal_to_main=True))
 for group in [1,2]:
  es=[e for e in idx[scene]['events'] if e['group']==group];start=round(es[0]['local_onset']*30);end=round((es[-1]['local_onset']+es[-1]['period'])*30);p=[r['parameters'] for r in rows[start:end+1]];pold=[r['parameters'] for r in src[start:end+1]];a=np.unwrap(np.arctan2([r[xp]/ax for r in p],[1+2*r[yp]/ay for r in p]));a-=a[0];sign=1 if a[-1]>=0 else -1;a*=sign;n=len(es);times=[float(np.interp(i*2*np.pi,np.maximum.accumulate(a),np.arange(len(a))/30)) for i in range(n+1)];periods=np.diff(times);assert max(abs(periods/es[0]['period']-1))<.03
  oldax,olday=(18,.75) if scene=='04_wrists_grip' else (ax,ay);oldphase=np.unwrap(np.arctan2([r[xp]/oldax for r in pold],[1+2*r[yp]/olday for r in pold]));newphase=np.unwrap(np.arctan2([r[xp]/ax for r in p],[1+2*r[yp]/ay for r in p]));error=float(abs(newphase-oldphase).max());assert error<1e-5
  out.append(dict(scene=scene,group=group,local_start_seconds=start/30,global_start_seconds=idx[scene]['global_start']+start/30,local_end_seconds=end/30,measured_periods_seconds=periods.tolist(),repetitions=float(a[-1]/(2*np.pi)),maximum_phase_error_radians=error))
 assert len(rows)-1==idx[scene]['preview_frames']
geo=read(Z/'geometry-audit.json');flips=sum(p['flipped_triangles'] for r in geo for p in r['parts']);assert flips==0
put(A/'timing-neck-protection.json',dict(period_measurements=out,neck_and_protected_controls=ranges,neck_full_parameter_dicts_identical=read(Z/'02_neck-poses.json')[0]['parameters']==read(T/'motions/02_neck-poses.json')[0]['parameters'],note='All neck parameter dictionaries tested below, not only extrema',all_neck_parameter_dicts_identical=all(a['parameters']==b['parameters'] for a,b in zip(read(Z/'02_neck-poses.json'),read(T/'motions/02_neck-poses.json'))),geometry_poses=len(geo),visible_triangle_sign_reversals=flips))
for f in ['track-summary.json','tracks.json','geometry-audit.json','protected-before.json']:
 shutil.copy2(Z/f,A/f)
contact=Image.new('RGB',(460*3,460*3),'#F7F3E9');crops={'02_neck':[660,100,720,720],'03_shoulders':[480,320,1088,1088],'04_wrists_grip':[500,330,1048,1048]}
for i,scene in enumerate(SCENES):
 im=Image.open(Z/'probe-render'/(scene+'_0-cream.png')).convert('RGBA');ghost=im.copy();ghost.alpha_composite(Image.open(Z/'overlays'/(scene+'-g1-trajectory.png')));arrow=im.copy();arrow.alpha_composite(Image.open(Z/'overlays'/(scene+'-g1-integrated.png')));x,y,w,h=crops[scene]
 for j,frame in enumerate([im,ghost,arrow]):contact.paste(frame.crop((x,y,x+w,y+h)).resize((460,460)).convert('RGB'),(j*460,i*460))
contact.save(A/'clean-ghost-integrated-460.png');put(A/'recommended-crops.json',{k:dict(x=v[0],y=v[1],width=v[2],height=v[3],output_window=460,baked_into_delivery=False) for k,v in crops.items()})
(OUT/'stage02-measurements.md').write_text('''# 拡大窓 工程2：実軌道・周期・形状の測定

2026-12-09。全動画はレンダー中。本書は測定結果の工程報告。

- 首5秒、肩・手首4秒、各方向4周を、ネイティブ読戻しの2成分から位相をほどいて実測。6区間とも周期±3%内、元の位相との誤差1e-5rad未満。
- 首は全フレームの全パラメータ辞書が本編と一致。振幅の拡大なし。頭頂の実軌道は2048出力で幅41.42px・高さ8.16px。大きい円へ描き替えていない。
- 肩のコピー専用変位3倍で、実際の右肘の軌道は幅89.69px・高さ33.48px、左は93.21×34.84px。手首の右手の遠位輪郭点は29.02×84.76px、左は30.66×82.81px。
- 460px窓の切り取り例では、肩の右肘の軌道は約37.9×14.2px、手首は約12.7×37.2px。動きと薄い軌道を合わせて読む設計。奥行きの真円を実測したという意味ではなく、正面へ投影された楕円状の軌道。
- 各種目1周の5フレーム刻み、計81ポーズで可視メッシュの三角形の符号反転0。全期間は10フレーム刻み＋最初の1周を毎フレーム評価して、頭頂／肘／手の実軌道を取得。
- R6肩すくめ・R7ひねりの定義は工程1の変更前後で一致。3制御値と顔補助は本編と同一の0。

`stage02-audit/clean-ghost-integrated-460.png` は左からクリーン／軌道線のみ／軌道線＋矢印の頭の仮合成。3段は首／肩／手首。比較シートだけの切り取りで、本納品は広い2048角を維持する。矢印の頭は組み立て担当が付けられる透過PNGとSVGも渡す。ゴースト動画自体は担当分けの追記どおり矢印なし。

数値は候補点の実測であり、最終の動画の読みやすさはエンコード後に別途確認する。静止画だけで通し動画合格とはしない。
''',encoding='utf-8',newline='\n')
print('STAGE02 AUDITED',len(out),len(geo),flips,flush=True)
