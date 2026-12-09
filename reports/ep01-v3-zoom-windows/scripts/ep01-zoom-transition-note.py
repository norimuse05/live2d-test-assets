exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
cases=[('03_shoulders',135),('03_shoulders',1329),('04_wrists_grip',1608),('04_wrists_grip',1648)];proof=[]
for scene,f in cases:
 src=read(T/'motions'/(scene+'-poses.json'));a=src[f-1]['parameters'];b=src[f]['parameters'];proof.append(dict(scene=scene,frame=f,local_seconds=f/30,main_parameter_changes={k:[a[k],b[k]] for k in a if a[k]!=b[k]},circle_controls_before_after={k:[a.get(k,0),b.get(k,0)] for k in ['ExShoulderCircleX','ExShoulderCircleY','ExWristRollR','ExWristPitchR']},outside_rotation_intervals=True))
put(OUT/'stage03-audit/inherited-preparation-return-transitions.json',proof)
note='''
## 残る制約：準備・戻しのポーズ切替

全フレームの変化量候補を実画像で確認したところ、肩のローカル4.500秒・44.300秒、手首の53.600秒・54.933秒付近は、本編から引き継いだ腕ポーズの切り替わりが大きい。首の大きな画素変化候補はまばたきだった。腕の候補はいずれも回転区間外で、肩用の拡大制御・手首用の拡大制御が0の場面。本編のArt選択／腕姿勢・手の置き方の制御値に切り替わりがあり、この窓制作では本編モーション変更禁止に従い残している。[制御値の前後](stage03-audit/inherited-preparation-return-transitions.json)。

**窓に見せるのはassembly-manifestの回転区間か、そこから切り出した説明見本にする。準備・戻しを含むファイル全長をそのまま窓へ出し続ける使い方は推奨しない。** 26秒の確認動画は回転区間の1周ずつを使っている。これは回転自体の欠陥を隠すための切り取りではなく、合意済みの「説明前の1周・逆向き最初の1周」を組み立てる使用区間を明確にするもの。本体側の準備・戻しも直す場合は別の制作範囲になる。
'''
for path in [OUT/'report.md',Z/'assembly-handoff.md',OUT/'assembly-handoff.md']:
 with path.open('a',encoding='utf-8',newline='\n') as f:f.write(note if path.name=='report.md' else '\n注意：準備・戻しには本編由来の腕ポーズ切替が残る。肩local4.500／44.300秒、手首53.600／54.933秒付近。窓はmanifestの回転区間または説明用の1周を使い、全長の準備・戻しまで窓に見せ続けない。詳細はreport.md末尾。\n')
path=REPO/'reviews/work-orders/ep01-v3-zoom-windows/round2-codex.md'
with path.open('a',encoding='utf-8',newline='\n') as f:f.write('\n申し送り：回転区間外の準備・戻しには本編由来の腕ポーズ切替が残るため、窓へ出す範囲はmanifestと説明用1周に限定する。時刻と制御値の前後を納品報告に記載した。本編モーションは変更していない。\n')
manifest=read(OUT/'assembly-manifest.json');manifest['known_limitations']=[dict(note='Inherited main preparation/return pose switches outside circle intervals; use stated turn intervals or pre-count extracts for window',source_local_times={'03_shoulders':[4.5,44.3],'04_wrists_grip':[53.6,54.9333333333]})];put(OUT/'assembly-manifest.json',manifest)
print('INHERITED TRANSITION LIMITATION DOCUMENTED',flush=True)
