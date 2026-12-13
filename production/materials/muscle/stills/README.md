# 筋肉パネル優先1 静止画v1（2026-12-13、ユーザー判定待ち）

赤=力が入る（#C11F13）、青=伸びる（#1F6FB2）、下地ピンク・骨ベージュは既存v3.6系と同色。クリーム地 #F7F3E9、座面・床線つき、800x800。

| ファイル | 主役筋 | 色 | 周期（動画化時） |
|---|---|---|---|
| muscle-pelvic-tilt-still-v1.png | 腹直筋（おなか）※外腹斜筋を隠して表示 | 赤 | 6秒 |
| muscle-trunk-twist-still-v1.png | 外腹斜筋・片側（わき腹） | 赤 | 10秒 |
| muscle-side-bend-still-v1.png | 外腹斜筋・片側（体の横） | 青 | 10秒 |
| muscle-shrug-still-v1.png | 僧帽筋 上部+中部（肩の上）※背面から | 赤 | 6秒 |
| muscle-arm-raise-still-v1.png | 前鋸筋（脇の下）※外腹斜筋を隠して表示 | 青 | 9秒 |

注意:
- 骨盤前後の「腰の後ろ」は正面図では見えないため、おなか側のみ。交互表示は動画化時に背面カットを足すか要判断。
- 肩すくめは僧帽筋が見える背面図。他4枚は正面やや斜め。
- 腕上げの前鋸筋は面積が小さめ。広背筋案は外腹斜筋に隠れてほぼ見えなかった。
- 左右反転はClaude側（panel-flip-table.md のルール）。
- 素材: Z-Anatomy (CC-BY-SA 4.0) / BodyParts3D (CC-BY-SA 2.1 Japan)。クレジットは概要欄側。
- 制作スクリプト: ~/workspace/tools/z-anatomy/work/torso_panels/render_torso.py

## 肩の上 v2（2026-12-13、ユーザー「よくわからん」受け作り直し）
- v1の原因: 僧帽筋の下部まで赤く、背中の大きな三角に見えた（Z-Anatomyの部位名が上下逆: "Ascending part"メッシュが上部）。
- v2は上部（首の付け根〜肩先）+中部だけ赤。案A=正面斜め・上から肩の斜面、案B=背面・首〜肩先＋上向き矢印。両案とも矢印つき、帯「肩の上」維持。
- ファイル: muscle-shrug-still-v2a.png / v2b.png、比較 muscle-shrug-compare-v2.png（v1|A|B）。判定待ち。
- 制作: ~/workspace/tools/z-anatomy/work/torso_panels/render_shrug_v2.py / render_shrug_v2a.py / comp_shrug_v2.py

## 動画化 v1（2026-12-13）
- ユーザー判定: 肩の上は案B採用（「bだな」）、他4枚はv1静止画採用。
- 出力: production/materials/muscle/muscle-<動き>-v1.mp4（800x800、24fps、無音、ループ可）
  - pelvic-tilt 6秒 / trunk-twist 10秒 / side-bend 10秒 / shrug 6秒（案B、矢印は上げに連動） / arm-raise 9秒
- 光らせ方: ピークは承認静止画そのまま。赤は入れる段で濃く、青は止める段で濃く、休止は薄く（v3.6系の明滅の型）。
- 骨盤の背面カットは入れていない（おなか側のみ）。
- 制作: ~/workspace/tools/z-anatomy/work/torso_panels/animate_panels.py
