exec(open('tmp/ep01-zoom-common.py',encoding='utf-8').read())
import re,shutil
G=Z/'overlays';idx={r['name']:r for r in read(T/'motions/index.json')};crops=read(OUT/'stage02-audit/recommended-crops.json');sources=[]
for scene in SCENES:
 groups=[]
 for group in [1,2]:
  p=G/(scene+f'-g{group}-integrated.svg');svg=p.read_text(encoding='utf-8');polygon=re.search(r'<polygon[^>]+/>',svg).group();points=re.search(r'points="([^"]+)"',polygon).group(1);tri=[tuple(map(float,s.split(','))) for s in points.split()];im=Image.new('RGBA',(2048,2048));ImageDraw.Draw(im).polygon(tri,fill=(37,91,104,215));im.save(G/(scene+f'-g{group}-head-only.png'));(G/(scene+f'-g{group}-head-only.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">'+polygon+'</svg>\n',encoding='utf-8',newline='\n')
  if scene=='02_neck':
   pts=re.search(r'<polyline points="([^"]+)"',svg).group(1).split();selected=pts[20:100];arc='<polyline points="'+' '.join(selected)+'" fill="none" stroke="#255B68" stroke-opacity="0.57" stroke-width="7" stroke-linejoin="round"/>';(G/(scene+f'-g{group}-short-arc.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">'+arc+polygon+'</svg>\n',encoding='utf-8',newline='\n');im=Image.new('RGBA',(2048,2048));d=ImageDraw.Draw(im);d.line([tuple(map(float,s.split(','))) for s in selected],fill=(37,91,104,145),width=7,joint='curve');d.polygon(tri,fill=(37,91,104,215));im.save(G/(scene+f'-g{group}-short-arc.png'))
  es=[e for e in idx[scene]['events'] if e['group']==group];start=es[0]['local_onset'];period=es[0]['period'];groups.append(dict(group=group,local_start_seconds=start,local_end_seconds=es[-1]['local_onset']+period,global_start_seconds=idx[scene]['global_start']+start,period_seconds=period,repetitions=4,trajectory=f'overlays/{scene}-g{group}-trajectory.png',integrated=f'overlays/{scene}-g{group}-integrated.png',head_only=f'overlays/{scene}-g{group}-head-only.png'))
 sources.append(dict(scene=scene,local_zero_in_main_seconds=idx[scene]['global_start'],duration_seconds=idx[scene]['duration'],fps=30,frames=idx[scene]['preview_frames'],clean=f'video/{scene}-clean-2048.mp4',ghost=f'video/{scene}-ghost-2048.mp4',recommended_crop=crops[scene],groups=groups,preview_before_count=dict(source_local_start_seconds=groups[0]['local_start_seconds'],source_duration_seconds=groups[0]['period_seconds'],playback_speed=1 if scene=='02_neck' else .75,duration_after_retiming_seconds=groups[0]['period_seconds']/(1 if scene=='02_neck' else .75),note='Assembly-only pre-count extract; full delivery remains regular tempo and phase-matched')))
put(Z/'assembly-manifest.json',dict(resolution=[2048,2048],background='#F7F3E9',flipped=False,primary_heading_baked=False,heading_for_assembly='動かし方の見本',main_video_seconds=604,sources=sources,shoulder_arrow_prototype=dict(file='video/03_shoulders-front-arrow-2048.mp4',duration_seconds=16,first_frame_corresponds_to_main_seconds=202,first_frame_corresponds_to_shoulder_local_seconds=8),overlay_rules=['Use clean video plus integrated overlay OR ghost video plus head-only overlay; do not put integrated ellipse over ghost ellipse twice.','Overlay PNG/SVG in 2048 coordinates before applying the same crop/scale to both layers.','Only screen-left/anatomical-right guide is drawn; no horizontal flip.','Ghost is off outside both four-turn intervals; particularly off during wrist grip.','For second group preview, use its first full cycle in sync with main.','Fade window 0.3 seconds at assembly; do not change delivered motion tempo.']))
(Z/'assembly-handoff.md').write_text('''# 拡大窓：組み立て担当への申し送り

正本は同梱assembly-manifest.json。全回数版は首58秒／肩48秒／手首＋グーパー56秒。各ファイルの0秒は本編136／194／242秒に対応。準備・反対向きへの移行・戻しも含むので、種目の先頭同士を合わせれば本編と同期する。

全素材2048×2048、人物のみ、地は#F7F3E9。クリーンとゴーストの画角・位置・解像度は一致する。広めの画角を維持し、寄りを焼き込んでいない。recommended_cropは460px確認用の例。顔を入れる範囲や余白は編集で変更できる。3D矢印試作だけは肩の前回し4周16秒を切り出しており、先頭を本編202秒へ合わせる。

## 矢印を仮で入れる方法

せいたろうの最新決定どおり、薄い軌道線1本＋矢印の頭1個を片側だけに置く。**clean動画＋integrated.png**を推奨。ghost動画を使う場合は**head-only.png**だけを足す。ghostへintegratedを重ねると軌道線が二重になるので避ける。SVGも同梱している。head-only／integrated／trajectoryは2048座標で揃っており、人物と一緒に同じ切り取り・縮小をかける。

首は安全上、本編と全く同じ小さい動き。頭頂の投影軌道は非常に扁平なので、読みやすさを優先する場合はshort-arc版を使える。大きな円へ描き替えていない。首の「後ろには倒さないでね。前だけで、小さく」は従来どおり本体側に置き、窓の中に詰め込まない。

肩3D矢印は比較試作で、ゴースト線を重ねていない。実際の肘の投影軌道に沿う白＋濃縁の太さ・透明度に差をつけた2Dグラフィックであり、解剖学的な3D測定を表すものではない。採否・配置は組み立て側とせいたろうが判断する。

## 説明中の見本と本番カウント

納品全回数版は首5秒／肩・手首4秒を維持。説明中だけの予告は、最初の1周を切り出し、首等速5秒、肩・手首0.75倍速で約5.333秒にする（合意済みClaude案）。全回数動画全体を遅くして本編へ重ねない。2組目は最初の1周だけ本編と等速・同位相で見せ、2周目の頭で消す。出し入れのフェード各0.3秒、見出しは全種目「動かし方の見本」。左右反転しない。

手首の全回数版には本編と同じグーパーが含まれる。回しの軌跡はグーパー中に表示しない。音声・カウント・窓の最終合成はこの納品の範囲外。本番合成の460px窓での最終採否はせいたろうの視聴。
''',encoding='utf-8',newline='\n')
print('OVERLAY AND ASSEMBLY HANDOFF READY',flush=True)
