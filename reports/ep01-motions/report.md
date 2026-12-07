# 第1本目：肩仕上げ・種目モーション報告

制作側の自己評価は **95/100**。判定範囲は第1本目の指定モーションを1080p・30fpsで表示した映像。最終採用はノリの見た目判定による。

[10分の無音通しプレビュー](video/secchan_ep01_silent_1080p.mp4) ／ [映像検品記録](audit/final-visual-review.json) ／ [肩仕上げ報告](../full-body/shoulder-polish/report.md)

![縮小表示の検品](evidence/encoded-video/small-display-360p-sheet.jpg)

## 完成したもの

正面と左右側面のCMO3、10種目＋導入・締めの13個のCAN3、SDK用MOC3・model3.json・テクスチャ・motion3.jsonを収録。膝は右30秒・左30秒に分けた。全尺は600秒、18,000フレーム、音声なし。確認用の節名ラベルだけを表示し、字幕・カウント数字は入れていない。

| セグメント | 通し時刻 | モデル | 編集用モーション |
|---|---|---|---|
| intro | 0–90秒 | front | [CAN3](motions/native/intro.can3) |
| 01_breath | 90–130秒 | front | [CAN3](motions/native/01_breath.can3) |
| 02_neck | 130–170秒 | front | [CAN3](motions/native/02_neck.can3) |
| 03_shoulders | 170–210秒 | front | [CAN3](motions/native/03_shoulders.can3) |
| 04_wrists_grip | 210–250秒 | front | [CAN3](motions/native/04_wrists_grip.can3) |
| 05_forward_raise | 250–300秒 | front | [CAN3](motions/native/05_forward_raise.can3) |
| 06_elbows | 300–350秒 | front | [CAN3](motions/native/06_elbows.can3) |
| 07_ankle_pumps | 350–410秒 | front | [CAN3](motions/native/07_ankle_pumps.can3) |
| 08_knee_right | 410–440秒 | right | [CAN3](motions/native/08_knee_right.can3) |
| 08_knee_left | 440–470秒 | left | [CAN3](motions/native/08_knee_left.can3) |
| 09_heel_march | 470–520秒 | front | [CAN3](motions/native/09_heel_march.can3) |
| 10_cooldown | 520–560秒 | front | [CAN3](motions/native/10_cooldown.can3) |
| closing | 560–600秒 | front | [CAN3](motions/native/closing.can3) |

回数は深呼吸3、首回し左右各4、肩回し前後各4、手首回し各4＋グーパー4、前方挙上6、肘曲げ6、つま先・かかと各8、膝伸展左右各4、かかと上げ8＋足踏み8歩、クールダウン3。[回数検証](audit/motion-plan-counts.json)と[実CAN3全フレーム読戻し](audit/discrete-controls-readback.json)を別に実施した。

## 格上げと修正

- 顔向きは単なる移動から、顔・メガネ・髪・耳・首が追随する左右±30の向きへ変更。[8秒往復動画](evidence/levelup/secchan_head_roundtrip_8sec.mp4)。ParamAngleYの作画キーは−15/0/15、首回しでは−9〜0を使用。
- 前方挙上は肩の高さまで動く腕を作成。上腕と前腕の重なりを調整し、絵の変形を共通ワープ、絵柄の選択を整数パラメータに分離。手は曲面UVへの引き延ばしをやめ、元の切抜きを一枚の面で動かした。これにより指先の重複線・半透明の残像を除いた。
- 左上腕は右袖の鏡像をやめ、原画の左袖に復帰。[中立比較](evidence/levelup/left-sleeve-neutral-comparison.png)。左の青バンドを維持。元の服から分離した内袖1,300画素はRGBを変えず腕へ所属替えし、高角度で外へ出る細い端を腕の内側へ収めた。
- 握り手を局所素材として追加。足踏み・つま先・かかとの制御を追加。足元が読めるよう該当種目に足元の拡大窓を表示した。イスの静的な脚も足の軌道に重ならない配置に変更し、人物の画素は変更していない。
- 膝伸展は採用済み側面モデルを使用。奥側の脚を静止状態で保持。左用はモデルを反転し、実際に赤バンドがある**手首**の1,406画素を青へ変更した。脚を塗り替えたのではない。アルファ差分0、バンド外RGB差分0。[照合](audit/band-recolor-audit.json)。左モデルの駆動IDは既存のExKneeRをそのまま使う。

## 見た目の検品

- 前方挙上の途中・保持・帰りで肩から手首まで接続し、以前の袖の大きなトゲ・背景透け・手の残像は連続抜粋に見えない。
- 手首・握り手は赤右／青左が読み取れ、膝に元の手が残らない。差分間の手首・重心位置は別途数値照合した。
- 左右側面の膝伸展で奥側の膝・すね・接地した足が残る。手前の脚は一本の輪郭として曲げ・途中・伸ばしを追える。
- 左袖は原画のしわ・影に復帰。顔の向きでは目鼻口・髪・メガネが追随し、呼吸・瞬きと併用して大きな分離が見えない。
- 640x360表示で腕・赤青バンド・握り手・膝の曲げ伸ばしが読める。足首と足踏みは足元の拡大窓で補足した。

全フレームの自動監査に加え、書き出したMP4を全フレーム復号して時刻を照合し、動作途中・保持・帰り・絵の切替・変化量の大きいフレームを密に抜き出して目視した。全18,000枚を人間のように一枚ずつ目視したという意味ではない。[動画復号検証](audit/encoded-video-verification.json)、[実動画の連続抜粋](evidence/encoded-video/)。

| モデル | 異なるポーズ | 端点込みサンプル | 反転 | 縮退 |
|---|---|---|---|---|
| front | 1898 | 16211 | 0 | 0 |
| right | 131 | 901 | 0 | 0 |
| left | 131 | 901 | 0 | 0 |

同一のfloat32制御値を持つフレームは同じNativeレンダリングへ対応付け、全18,000フレーム＋13端点を監査した。R6では147個のパーツ・デフォーマを数値比較し、変更が手の面10個だけであると証明したうえで、不変の85メッシュのR5全フレーム監査を継承。変更した手10枚は全1,898ポーズを再評価し、全画像を再レンダリングした。[依存関係の証明](audit/r5-r6-dependency-proof.json)。同じ姿勢で差分を切り替えたときの手首・重心の差は0.001画素未満。[登録精度](audit/hand-registration-proof.json)。

全フレーム対応表、画像RGBAハッシュ、穴・孤立片・変化量の候補、実CAN3読み戻し、メッシュ情報と継承元の数値監査は [all-frame-data.zip](audit/all-frame-data.zip) に収録。穴や孤立片の数は候補抽出であり、椅子・腕と胴体・脚間の意図した空間まで自動不合格にはしない。

正面の各セグメントで、変化量最大の候補を同じフレーム番号・同じ公開制御値のR4と比較した。追加の絵選択・接続制御は別記し、R4を合格版として扱わない。[比較データ](audit/worst-before-after.json)。

| セグメント | ローカルフレーム | 通し時刻 | 前後比較 |
|---|---|---|---|
| intro | 30 | 1.000秒 | [37px候補](evidence/r4-r5-worst-comparison/intro_f00030.jpg) |
| 01_breath | 20 | 90.667秒 | [44px候補](evidence/r4-r5-worst-comparison/01_breath_f00020.jpg) |
| 02_neck | 233 | 137.767秒 | [348px候補](evidence/r4-r5-worst-comparison/02_neck_f00233.jpg) |
| 03_shoulders | 135 | 174.500秒 | [9885px候補](evidence/r4-r5-worst-comparison/03_shoulders_f00135.jpg) |
| 04_wrists_grip | 108 | 213.600秒 | [6832px候補](evidence/r4-r5-worst-comparison/04_wrists_grip_f00108.jpg) |
| 05_forward_raise | 283 | 259.433秒 | [7096px候補](evidence/r4-r5-worst-comparison/05_forward_raise_f00283.jpg) |
| 06_elbows | 763 | 325.433秒 | [6809px候補](evidence/r4-r5-worst-comparison/06_elbows_f00763.jpg) |
| 07_ankle_pumps | 197 | 356.567秒 | [142px候補](evidence/r4-r5-worst-comparison/07_ankle_pumps_f00197.jpg) |
| 09_heel_march | 863 | 498.767秒 | [478px候補](evidence/r4-r5-worst-comparison/09_heel_march_f00863.jpg) |
| 10_cooldown | 209 | 526.967秒 | [7818px候補](evidence/r4-r5-worst-comparison/10_cooldown_f00209.jpg) |
| closing | 30 | 561.000秒 | [37px候補](evidence/r4-r5-worst-comparison/closing_f00030.jpg) |

## 保存・書き出し・運用

Cubism Editor 5.3.04で保存・再起動・再読込後に代表19ポーズを比較。[再読込差分](audit/reopen-pixel-proof-r6.json)。RGBA完全一致は17ポーズ、微差があるものは2ポーズ。白黒背景合成後の最大差は1.2/255。微差も記録し、完全一致したことにはしていない。[Editorバージョン表示](audit/editor-status.json)。

SDKの3モデルと13モーションについてMOC3ヘッダー、相対参照、テクスチャ、曲線数・時間を照合。Nativeが付ける1フレーム分の冗長な末尾保持だけをSDK用コピーから除き、元のNative出力も保持した。[SDK検証](audit/sdk-integrity.json)。**独立したSDKアプリでの再生は未検証**であり、Editor映像の合格と同一視しない。

絵の選択と握り手・接続の切替はSTEP曲線を使用し、途中時刻で複数の絵を半透明にしない。STEP化前後の30fps全制御値はfloat32で一致し、全フレームの監査映像と対応する。[同値検証](audit/r5-step-pose-equivalence.json)。通常の形状変形は連続曲線のまま。

各CAN3はC:\live2d-test\ep01-resultsのモデルを参照して作成している。別PCで編集するときはモデル参照先をmodels内のCMO3へ付け直す。SDKはsdk/front・right・leftのmodel3.jsonを入口にする。左右別モデルのモーションを混用しない。

## 素材と編集原稿

保護したマスターは [secchan-master-v1.png](source/secchan-master-v1.png)。元の全身原稿は [採用済み全身PSD](../full-body/phase1/r2/materials/secchan_fullbody_final_manuscript.psd)。追加素材は [EP01素材原稿](source/secchan_ep01_material_supplement.psd) にbase/extを分けて収録した。この追加PSDはリグの往復用PSDではなく、最終の形状・UV・階層はCMO3が正本となる。

手の10枚は元レイヤーの切抜きとRGBA完全一致。[市松検品](evidence/flat-hand-source-checker.png)／[数値](audit/flat-hand-source-qa.json)。1〜2画素の穴・孤立片候補は原画の縁の微小部分として記録し、別パーツ混入や大きな欠損と混同していない。運動用の上腕・前腕は輪郭を揃えるアルファ処理をしたが、RGBは変更していない。元のbaseファイルは上書きしていない。

## 詰まった点・残る制約

- 95点は指定動画の自己評価。残る5点は正面の前後方向・小さな回旋の奥行き表現と動作の自然さに改善余地があるため。音声入り本番の完成度を採点したものではない。
- 肩回しの肘の円と手首回しは正面への小さな投影表現。大きな3D回旋ではない。より明瞭な回旋が必要なら斜めの差分作画か側面補助を追加する。
- クールダウンは大きく挙上して内側へ戻す弧で表現し、腕の完全な360度回転は作っていない。全周を必要とする台詞なら動作差分追加、または台詞を弧に合わせる。
- 前方挙上・肘曲げはExArmArt／接続制御／ExShoulderPoseを含む提供CAN3・motion3を使う。旧ExElbow単独の大値は粗が残り、種目6は新しい前方・肩姿勢制御で実装した。旧肘制御はクールダウンで検証済みの0〜6のみ使用。
- 任意のパラメータ全組合せは保証しない。提供ライブラリの範囲外を作る場合は再監査する。
- 独立SDKアプリでの再生は未検証。書き出し構造・相対参照・STEP曲線は検証済みだがEditorレンダリングと同等とはまだ断言しない。

- R1は多数の反転・縮退で不採用。R4も細い内袖の突起・半透明の重なり・指先の引き延ばしが残り不採用。未合格版を95点として納品していない。
- R5では手の差分の登録位置を再調整。手1種類だけの代用は形が不自然で不採用とし、R6で手首・重心・幅を揃えた。手の画像自体は変更していない。
- Cubismは作業の累積で私有メモリが増えた。保存済みモデルと再実行可能なスクリプトを確認し、Cubismのみ再起動して復旧した。JavaのXmx設定だけで総メモリ使用が抑えられるとは確認できていない。
- 不透明度−1を試す案は自動承認レビューに範囲外・モデル不正化の恐れとして拒否され、未実行。標準の0〜1と共通ワープの構成へ変更した。
- 声・字幕・カウントは今回の対象外。医療上のフォーム監修を完了したという報告ではない。

バックアップ・全Native PNG・未採用版はC:\live2d-test\ep01-resultsに保持。Gitには最終モデル・動画・比較画像・監査データを収録し、作業中の巨大なキャッシュは含めていない。
