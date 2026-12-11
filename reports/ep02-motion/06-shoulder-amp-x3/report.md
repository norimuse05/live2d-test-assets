# 工程6：肩回しの振幅拡大（×3）— Claude（PC・Cubism MCP）

2026-12-11 夜。`reviews/ep02-motion/addendum-shoulder-amplitude.md` への対応。合格かどうかは断定しない。最終判定はユーザーの目。

## 決定
- 振幅は ×3。4段階（×1/×2/×3/×4）の静止画比較を見て、ユーザーが「3」と回答（2026-12-11 22:59 JST）。
- 比較画像: [contact_amp_x1-x4.png](contact_amp_x1-x4.png)

## 原因
- ExShoulderCircleX/Y はパラメータとしては上限まで使っていた。ただ、動きの幅がモデルの側で小さく作られていた。
  - Exercise_elbow_R / Exercise_elbow_L（回転デフォーマ）の円周キーフォームは、原点のずれが X ±20、Y ±16 しかない。
  - Ep01_elbow_circle（ワープ）の円周キーフォームは、最大変位が親空間で約0.015しかない。
- 既存のモーション（circle-slow-45s）は Y が −1〜0 の片側しか使っていない。そのため軌跡が半円になっていた。

## 変更内容（R7のコピー上で実施。R7原本は開いていない）
- Exercise_elbow_R/L：ExShoulderCircleX/Y ≠ 0 の各キーフォームについて、同じ HandsLap/ShoulderPose の (0,0) キーからの origin のずれを3倍にした。
- Ep01_elbow_circle：(0,0) 以外の8キーフォームについて、(0,0) キーからの頂点の変位を3倍にした。
- 確認クリップでは Y を `Y' = 2*Y + 1` に読み替え、−1〜+1 の全域を使って円にした。
  - 本番のモーションでも、Y の読み替えか全域を使う作り直しが必要。
  - 準備区間から周回に入る所で Y の値が跳ぶ（0→+1）。そこはなじませる処理が要る（未対応）。
- 保存先（PC上のみ。40MBのためリポジトリには入れていない）: `C:\live2d-test\claude-work\shoulder-amp\secchan_R7_shoulder_amp_x3.cmo3`

## 確認クリップ（ゆっくり版8秒/周、各1周、1080p、無音、鏡映し1回、背景 bg-livingroom-v2.1-b）
- [front-8s-1080p-x3.mp4](front-8s-1080p-x3.mp4)（circle-slow-45s の 8〜16秒）
- [back-8s-1080p-x3.mp4](back-8s-1080p-x3.mp4)（同 24〜32秒）
- 代表コマ: [clip-contact-front-back.png](clip-contact-front-back.png)（上が前回し、下が後回し。30フレームごと）
- 見る所：肘の先が、前回しと後回しで逆向きの円を描いて見えるか。

## 未了
- 符号反転候補の数値検査（Codex方式の266通り）は未実施。
- 通常版（5秒/周）への適用は未実施。同じモデル（×3）を使えば、組み立て側の時間調整だけで済む見込み。
- 再現スクリプト: [scripts/](scripts/)（MCPをstdioで直接呼ぶ。`amp.py` で倍率を当てる、`clip.py` で書き出す）
