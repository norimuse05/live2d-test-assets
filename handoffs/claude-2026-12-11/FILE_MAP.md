# ファイルと依存の案内

すべてリポジトリ相対。全成果物パスはartifact-index.json、主要SHAはmanifest.json。

- reviews/codex-final-instruction.md：役割・節約・キューの正本。
- reviews/ep02-motion/instruction.md、addendum-shoulder-amplitude.md：元発注と次の修正。
- reviews/ep02-motion/timetable-addendum.md：速度/回数の追送。600秒表を勝手に再設計しない。
- reviews/ep02-motion/approval-neck-turn.md、approval-neck-tilt.md：採用記録。
- reviews/ep02-zoom-handedness/decision-final.md：本体/窓/サムネ/Shortsは鏡映し、背景固定。
- reviews/neck-safety/decision-final.md、ep02-04-scripts/decision-final.md：首と種目の設計。古い周期を最新値より優先しない。
- reports/ep02-motion/report.md、handoff-manifest.json：現在成果、尺・ハッシュ・制限。
- reports/ep02-motion/01-neck-turn：採用済み40秒CAN3/motion3/MP4。
- reports/ep02-motion/02-neck-tilt：採用済み40秒と**今回の出発モデル**。
- reports/ep02-motion/04-shrug：48秒/36秒Native、確認各6秒。
- reports/ep02-motion/05-circle-slow：旧小振幅45秒Native、前後各8秒の不合格比較基準。
- reports/ep02-motion/scripts：保存・レンダ・既存geometry関数利用の実装例。
- reports/model-round2/final-A-R7：基礎R7・SDK・検証、final-B-R6：肩すくめ/未達条件。
- reports/ep01-v3-breath-fix：深呼吸修正済み604秒無音ベース、ep01-v3-retiming：13区間Native。
- reports/ep01-v3-zoom-windows：肩の滑らか変位とその検証（窓用、主表示ではない）。
- reports/ep04-trial/step4：ユーザー採用40%/9秒原指示版。下位addendumは中止。
- production/ep01-v3：Claude側の組み立て成果。Codex無音ベースを公開済み完成版と混同しない。
- refs/background/bg-livingroom-v2.1-b.png：固定背景。
- reports/ep01-motions/source/secchan-master-v1.png：正式正面マスター。

## 保存した補助コード

runtime-snapshot/はローカル現物のコピー。元パス/サイズ/SHAはmanifest.json。

- model_work.py：import用stdio helper。直接実行禁止。
- tmp/mr2-common.py：raw/read/put/digest/sha/render共通。
- tmp/ep01-breath-common.py、ep04-common.py：EP02共通依存。固定PIDを更新する。
- tmp/mr2-demo-audit.py：geometry()だけを再利用。全実行は旧デモを出力するため不可。
- tmp/ep01-zoom-shoulder-smooth-probe.py：smooth_forms()の実装例。mainは旧UID/出力へ書くので不可。
- tmp/ep01-zoom-prepare.py：単純3倍の旧案。不採用なのでそのまま実行しない。
- tmp/ep01-zoom-finalize-r2.py：最終化の経過資料。
- tmp/ep01-v3-common.py、ep01-zoom-common.py、ep01-v3-timing-audit.py：旧入力/旧PIDへの依存に注意。

local-state-snapshot/はEP02開始時のinventory・編集前リグ定義・旧stateなど。**現在のEditor状態や側屈後の頭定義ではない。** 最新定義は提出CMO3から取り直す。保存JSONで現在のモデルを丸ごと上書きしない。

## リポジトリ外：同じPCに残る

C:/live2d-test/ep02-motion/ に現物モデル、全poses、render-index/frame-map、透過PNG、動画。C:/live2d-test/ep01-v3-zoom-windows/ に平滑化済み肩ズームモデルとsource-objects。

第1本目の色調整済み左右側面は C:/live2d-test/model-round2/stage1r3/secchan_round2_step01_color_right.cmo3 / secchan_round2_step01_color_left.cmo3。ep01-v3-retiming/source-models.jsonに由来。古い試作Bだけを取り直してイスや色調整を落とさない。

C:/live2d-test/handoff/START_HERE.txt とAGENTS.mdはGitHub運用前のZIP受渡し履歴。古いinboxを最新発注と誤認して自動処理しない。旧モデルは削除しない。

全中間ファイル/ライブラリ/インストーラは再アップロードしない。同じPC前提で外部依存の存在をenvironment.jsonに記録した。別PCではモデル再リンクとPython依存が別途必要。

スナップショットの改行はGit保存用にLFへ統一した。元ファイルのSHAはsource_sha256、保存コピーのSHAはsha256としてmanifest.jsonに併記。元ファイル自体は変更していない。
