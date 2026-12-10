# Reuse the same final-preview encoder. Only the motion inputs/duration change.
from pathlib import Path
code=Path('tmp/ep02-shrug-video.py').read_text(encoding='utf-8')
code=code.replace("T=B/'shrug'","T=B/'circle-slow'").replace('04-shrug','05-circle-slow').replace("['normal','hold']","['front','back']").replace('-6s-1080p','-8s-1080p').replace('range(180)','range(240)').replace('count==180','count==240').replace('seconds=6,','seconds=8,').replace('[0,59,60,61,89,90,91,179]','[0,59,60,61,119,120,121,239]')
report='''# 工程5b：肩回しゆっくり版の確認クリップ

[前1周8秒](front-8s-1080p.mp4)／[後1周8秒](back-8s-1080p.mp4)。前後各2周のNativeモーションから各最初の1周だけを1回ずつ出力。1080p、無音、ラベルなし。背景固定、人物モデルの反転は1回。拡大窓・全45秒の再レンダ・Shortsは作っていない。

[前の境界代表画像](front-encoded-boundaries.jpg)／[後の境界代表画像](back-encoded-boundaries.jpg)。1/4周付近f59/60/61、半周付近f119/120/121、最後f239を同じ画角で抽出。各240フレームを全復号し、8秒を確認した。[動画仕様](video-verification.json)。代表静止画は再利用し、追加描画は途中姿勢だけ。

今回の実装は既存の小さい周回を遅くしたもの。肘の形の変化はあるが、正面では前回し／後ろ回しの違いが強く出る構図ではない。方向が十分読めるという合格断定はしない。ユーザーの実表示確認で不足なら、この提出から無断で振幅を増やしたり、新しい窓・軌跡・矢印を制作したりせず判断を返す。

準備8秒・周回32秒・戻り5秒を含む45秒のCAN3/motion3は工程5aへ保存済み。周回の指定数値検査は266通りで符号反転・縮退候補0。既存の準備・戻り区間は新規レンダしていない。
'''
start=code.index(" (OUT/'video-report.md').write_text(");end=code.index(" print('SHRUG MEDIA COMPLETE'",start)
code=code[:start]+" (OUT/'video-report.md').write_text("+repr(report)+",encoding='utf-8',newline='\\n')\n"+code[end:]
code=code.replace('SHRUG','CIRCLE')
exec(compile(code,'ep02-circle-preview-reused','exec'))
