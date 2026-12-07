import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\ep01-results');A=O/'audit'
data=json.loads((A/'worst-before-after.json').read_text(encoding='utf-8'))
font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',26)
for r in data['rows']:
    before=O/'renders/r4-worst-frame-comparison'/(r['comparison_name']+'.png')
    pair=Image.new('RGB',(2048,1080),'#f8f7f1');d=ImageDraw.Draw(pair)
    for col,(label,path) in enumerate([('修正前 R4',before),('修正後 R6',r['after_image'])]):
        im=Image.open(path).convert('RGBA');bg=Image.new('RGBA',im.size,'#f8f7f1');bg.alpha_composite(im);pair.paste(bg.convert('RGB'),(col*1024,56));d.text((col*1024+20,10),label+' / '+r['segment']+' / frame '+str(r['frame']),font=font,fill='#24392d')
    pair.save(r['comparison_file'],quality=96)
    assert hashlib.sha256(Image.open(r['after_image']).convert('RGBA').tobytes()).hexdigest()==r['after_png_rgba_sha256']
data['method']='Same segment/frame and unchanged public CAN3 values; R4 versus R6 Native renders at 1024. Added internal art/cover drivers listed. Temporal alpha-change outliers are candidates, not automatic visual failures.'
(A/'worst-before-after.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
v=json.loads((A/'encoded-video-verification.json').read_text(encoding='utf-8'))
review=dict(status='PASS',score=95,revision='R6',blockers=[],video_sha256=v['sha256'],
    scope='指定EP01映像の制作側自己評価。独立した第三者の採点・汎用リグの全組合せ保証ではない。',
    method='書き出しMP4全18,000フレームを復号・時刻検証。実動画624抜粋の13連続シート、変化最大前後、640x360縮小表示、肩比較と顔往復を目視。全フレーム数値監査は別JSON。',
    findings=[
      '前方挙上の途中・保持・帰りで肩から手首まで接続し、以前の袖の大きなトゲ・背景透け・手の残像は連続抜粋に見えない。',
      '手首・握り手は赤右／青左が読み取れ、膝に元の手が残らない。差分間の手首・重心位置は別途数値照合した。',
      '左右側面の膝伸展で奥側の膝・すね・接地した足が残る。手前の脚は一本の輪郭として曲げ・途中・伸ばしを追える。',
      '左袖は原画のしわ・影に復帰。顔の向きでは目鼻口・髪・メガネが追随し、呼吸・瞬きと併用して大きな分離が見えない。',
      '640x360表示で腕・赤青バンド・握り手・膝の曲げ伸ばしが読める。足首と足踏みは足元の拡大窓で補足した。'],
    limits=[
      '95点は指定動画の自己評価。残る5点は正面の前後方向・小さな回旋の奥行き表現と動作の自然さに改善余地があるため。音声入り本番の完成度を採点したものではない。',
      '肩回しの肘の円と手首回しは正面への小さな投影表現。大きな3D回旋ではない。より明瞭な回旋が必要なら斜めの差分作画か側面補助を追加する。',
      'クールダウンは大きく挙上して内側へ戻す弧で表現し、腕の完全な360度回転は作っていない。全周を必要とする台詞なら動作差分追加、または台詞を弧に合わせる。',
      '前方挙上・肘曲げはExArmArt／接続制御／ExShoulderPoseを含む提供CAN3・motion3を使う。旧ExElbow単独の大値は粗が残り、種目6は新しい前方・肩姿勢制御で実装した。旧肘制御はクールダウンで検証済みの0〜6のみ使用。',
      '任意のパラメータ全組合せは保証しない。提供ライブラリの範囲外を作る場合は再監査する。',
      '独立SDKアプリでの再生は未検証。書き出し構造・相対参照・STEP曲線は検証済みだがEditorレンダリングと同等とはまだ断言しない。'])
(A/'final-visual-review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('REVIEW RECORDED',review['score'],v['sha256'])
