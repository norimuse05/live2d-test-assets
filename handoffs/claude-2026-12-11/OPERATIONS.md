# MCP・PC環境・操作ノウハウ

## 接続と起動

- リポジトリ C:/live2d-test/assets、origin https://github.com/norimuse05/live2d-test-assets.git、main。
- Cubismは **5.3.04固定**。5.3.05へ更新しない。導入済みNative MCPはポータブルv0.4.1。
- 実機生成済みstdio設定を [mcp-config.example.json](mcp-config.example.json) に写した。Claudeの既存設定へこのサーバーだけ追加し、他の設定を消さない。Claudeのアカウントや全体設定を勝手に上書きしない。
- Python C:/live2d-test/native-mcp/Cubism53-Native-MCP/runtime/python/python.exe。
- launcher C:/live2d-test/native-mcp/Cubism53-Native-MCP/app/launcher.py。
- profile C:/live2d-test/config/Cubism53MCP/profiles/default/settings.json。ローカル参照のみ。公開repoへプロファイル・ブリッジtoken・個人configを丸ごとcommitしない。
- 同じWindowsユーザーセッションで接続。GO後にEditor状態を確認し、必要なら5.3.04を起動→cubism_native_connect→cubism_native_status(lightweight=true)→現在UIDを取得。初回連携承認・UAC・ログインはユーザーが行う。
- 複数Editorなら現在の対象PIDをCUBISM53_EDITOR_PIDへ。古いPID 21832や27720を固定で使わない。複数の接続クライアントは同じEditor文書・取り消し履歴を共有する。
- open_projectのタイムアウトは読込完了後に起きた例もある。statusで確認し、重複して開かない。旧state.jsonのUIDで編集しない。
- 詳細はインストール済みREADME.ja.md。必要時の診断は同梱Pythonで launcher.py doctor --profile-file <上記profile>。接続拒否をPSD不良と誤診しない。今回の引継ぎ時点は未接続で、Claudeでの成功は未検証。

## Python依存と古いスクリプトの落とし穴

旧cwdは C:/Users/seita/OneDrive/Documents/ChatGPT/楽しい動画作成。このフォルダの別チャンネル方針をLive2Dの企画へ混ぜない。PIL/NumPy/SciPyは C:/live2d-test/tools/material-python、avとffmpegは旧cwdのtmp/video-tools。所在はenvironment.json。

EP02コードは reports/ep02-motion/scripts/。exec(open('tmp/ep04-common.py'))→ep01-breath-common.py→mr2-common.py と相対パスで読み込む。runtime-snapshot/に現物を同梱した。

- **一括で再実行しない。** ep02-motion-start.pyは既存出力を上書きできない。ep02-neck-tilt-rig.pyを完成モデルへ再適用するとZを二重に足すおそれがある。
- ep01-breath-common.pyは旧PID21832、ep01-v3-common.pyは旧PID27720を固定する。共通コード読込後にclientを再定義するものもあるため、最終の接続先を確認する。
- B/T/O/E/OUT/Uなどの保存先・UIDも旧作業向け。完成モデルを新たに開き、新しい作業ドライバでUID・保存先を明示する。
- model_work.pyはimport用。**直接実行禁止**。古いUIDへ自動メッシュ等をするmainを持つ。
- model_work.client()はPIDなしの同梱stdio入口。まず対象Editorを確認し、必要なら新PIDを指定する。MCPツール名はstdioではcubism_native_接頭辞。クライアント側の名前空間は環境で異なる。
- 同梱connection_probe.pyはモデル編集をしないstatus/tools確認用。--go-connectはGO後のみ。これはClaudeでの接続成功を保証するテスト済みスクリプトではない。

## 形状

1. object(geometry=true,form_guids=[])はsource_positions/indices等を軽く得る用途。フォーム全量と混同しない。
2. evaluate(...poses...,base_pose='default')のcanvas_positionsが実評価座標。呼出し後はパラメータ復元。
3. **set_form_positionsへ入れるのは親ローカル座標**。canvas座標を直接入れない。中立対応からアフィンを求め残差を確認し、変位を逆写像する。
4. 増幅は中立＋変位で考え、肩・手の固定すべき高さへ滑らかに0接続する。格子の一部だけを押し、袖の細い三角形を潰さない。
5. キャップ複製はUV・親・描画順・キーを確認。元腕との対応頂点差は複合姿勢で確認する。複製は元パーツの隠れ描画を自動生成しない。
6. set_mesh_topologyのpositionsはsource_positions側。フォーム/UVの再対応を知らずに間引きしない。試作A軽量化2案は中間透けで不採用だった。
7. 隠れ部分は同一パーツの延長描画。別部位の絵の重複保持や、メッシュで素材欠陥を塗り伸ばす処理はしない。
8. 大きい編集前に別名コピー。R7と採用済み首・肩すくめ・ひねりを保護する。フォーム数値と素材RGBA保持を区別する。

## 保存・メモリ

- save_as_newは既存パスを拒否する。既存を削除せず新しい工程名へ保存。
- 大量更新は可能ならedit_batch plan→applyへまとめる。細かい呼出しを大量に繰り返すとEditorが保存不能/応答不能になった。
- レンダは30〜40姿勢程度のバッチ、終了後release_renderers。巨大geometry JSONをチャットへ出さない。
- メモリ不足時は確認済みバックアップと修正スクリプトを守る。以前はユーザー許可のうえCubismだけ再起動した。未保存のユーザー編集を勝手に捨てない。PC全体再起動を第一手にしない。
- 同じ障害は方法を変えて最大3回、代替2つまで。実際の試行とエラーを記録する。

## タイムラインと映像

- 30fpsで9秒は270枚(0〜269)。f270は検査終端。271枚のsceneは9.033秒になる。40秒1200枚、8秒240枚、6秒180枚。
- Native読戻し/motion3は小数3桁へ丸まる。先に3桁へそろえ、読戻した値でレンダする。
- 描画切替ExExerciseActive/ExArmArt等はstep、変形はlinear。クロスフェードの二重腕・赤バンド残像に注意。
- scene loop=falseでもmotion3 Meta.Loopはtrueで出た。再生側で停止/反復を制御する。CAN3はローカルモデル参照を保持するので別保存先では再リンク。
- render helperはmanifestがあればスキップする。条件変更時に同じ出力先を使うと古い画像を誤採用する。版別フォルダ・パラメータhashを使い、同条件の既出静止画は再利用する。
- **Native1792pxと1080p実表示pxを混同しない。** Native→1024角RGBA→1019角で(450,30)へ配置。変位換算は1019/1792。Native42.5pxは実表示約24.2px。
- 背景 refs/background/bg-livingroom-v2.1-b.png。モデルRGBA（人物と一体のイス）を1回反転してから背景へ合成。窓は反転済み本編から切り出し、再反転しない。字幕/矢印/数字は後で正向きに載せる。
- 旧背伸びShortsは本体(656,0)-(1264,1080)→1080x1920。今回指示のないShortsは追加しない。
- 静止画先行、動画は最終前後各1本。通常5秒/ゆっくり8秒で同じ姿勢画像を使い回し、全尺を再描画しない。

## 検品・SDK・Git

既存mr2-demo-audit.pyのgeometry()をそのまま再利用。EP02では現在可視メッシュのtopologyと重複除去姿勢を入力した。ドライバ例はep02-circle.py。関数以外のmainは旧背景・旧モデル・旧動画を出すので全体実行しない。新しい品質ツール開発はせず、指定の符号反転候補・境界画像に絞る。数値0は目視合格ではない。

Sdk初回はイス9素材のアトラス未配置で失敗。書出し用コピーで2048ページへ等倍配置して成功した。編集正本を上書きしない。旧R7 moc3に新しいEP02側屈キーは含まれない。EP02では新SDK一式は未書出し。SDK書出し成功と独立プレーヤー実再生は別（R7独立再生は未確認）。

git status/origin→pull。他の変更をstash/破棄しない。ghは C:/live2d-test/tools/gh/bin/gh.exe、アクティブnorimuse05を確認。別のメインアカウント/global Git設定に触れない。新規の自分の成果だけstage→diff --cached --check→commit→pull --rebase→push。競合は他人の変更を捨てず停止。token・個人configはcommitしない。

既存review-codex.md・他者レビュー・decision-final.mdは編集しない。新規Claude作業報告/新ラウンドで受渡し。既存Codex回答への追記は自動承認で拒否された経緯がある。同じ既存ファイル編集を別経路で迂回しない。今回ユーザーが許可したのは、新しい移管資料の作成と、ClaudeへGO後の担当交代。
