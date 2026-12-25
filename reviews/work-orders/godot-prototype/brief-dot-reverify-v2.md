---
status: open
reviewers: [dot]
---

# dot再検証依頼（Godot試作 腕上げ v2、Claude納品 2026-12-25）

発注: reviews/work-orders/godot-prototype/brief.md（せいたろう承認）
改修指示: 同フォルダ addendum-fix.md「せいたろう決定 dot推奨: 同一腕上げ改修（肩・脇・イス・太もも待機）優先」
前回検証: 同フォルダ review-dot.md（v1、36b61fd）
検証指示: 同フォルダ addendum-dot-verify.md「完了後dot検証: 既存版との並列比較、継ぎ目・左右・回数」
納品報告: reports/godot-prototype/README.md の v2 節（fd81d73）

## 検証対象（reports/godot-prototype/）
- godot-arms-v2.mp4（v2単体）
- compare-v2.mp4（左=Live2D既存、右=v2）
- stills/v2-compare-contact.png、stills/v2-shoulder-1.6s-3.0s.png、stills/v2-poses-before-cardigan-fix.png

## 確認項目（実映像で）
- P0イス: 脚がすねの外に見え、浮いて見えなくなったか。箱形のイス（R7のRoundishではない）の違和感の程度
- P0太もも待機: 始め・終わり（0〜0.3秒／5.7〜6.0秒）に手が太ももに置かれているか。体の横を経由する時間割が既存Live2D版と並べてそろっているか。前腕の奥行き（短縮）がない点の違和感
- P1肩・脇: 肩上端の角、脇のぎざつきが v1 から改善したか。自己申告の「脇の下に濃い緑の細い縁」（左脇）の実態、肘の折り目
- 並列比較: 動きの大きさ・タイミング・頂点姿勢、左右（赤=画面右）、回数（1周期、上げ・止め・下ろしの区切り）
- ループ: 開始と終了の姿勢一致、継ぎ目の段差。既存Live2D待機へ直接つなげない点の確認

合否は付けず、時刻付きで指摘し、同フォルダ review-dot-v2.md に書いてください（v1 の review-dot.md は上書きしない）。
