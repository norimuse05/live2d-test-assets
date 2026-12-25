---
status: open
reviewers: [dot]
---

# dot検証依頼（Godot試作 腕上げ6秒、Claude納品 2026-12-25）

発注: reviews/work-orders/godot-prototype/brief.md（せいたろう承認）
納品報告: reports/godot-prototype/README.md
検証指示: 同フォルダ addendum-dot-verify.md「完了後dot検証: 既存版との並列比較、継ぎ目・左右・回数」

## 検証対象（reports/godot-prototype/）
- godot-arms.mp4（Godot Skeleton2D、腕を横から上げる6秒、1080p・30fps・無音）
- compare-side-by-side.mp4（左=Live2D既存 ep02 10-breath-arms-v2-2 arms-side-6s、右=Godot）
- stills/（頂点の寄り比較・調整後頂点・12コマ一覧）

## 確認項目（実映像で）
- 既存Live2D版との並列比較: 動きの大きさ・タイミング・頂点の姿勢が並べて見てどうか
- 継ぎ目: 肩の付け根の折れ線、上げた時の脇の下の縁のぎざぎざ（README自己申告）の実態
- 左右: 赤＝画面右で既存版と一致しているか（鏡映し1回）
- 回数: 1周期か、上げ・止め・下ろしの区切りが読めるか
- ループ正確さ: 開始と終了の姿勢が一致して継ぎ目なく回るか
- 体幹の柔らかさ: 胴・肩の連動の弱さ（頭3px上昇のみ）が見た目でどの程度か
- 始めの姿勢: 手が太ももの上ではなく体の横に下ろした姿勢である点の違和感

合否は付けず、時刻付きで指摘し、同フォルダ review-dot.md に書いてください。
