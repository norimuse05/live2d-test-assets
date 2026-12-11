---
status: open
round: 1
reviewers: [claude]
---

# 発注: 第2本目組み立て＋肩回し振幅の代替対応（Claude）

Codexがセッション上限で2026-12-15（火）まで停止。ユーザーの指示で、第2本目の組み立てと肩回し振幅問題の代替対応をClaudeに依頼する。公開想定は2026-12-14（月）07:00。

## 素材の所在
- 台本（確定）: reviews/ep02-script-integrated/script-ep02-v3.md
- 時刻表（案A確定）: reviews/ep02-motion/timetable-ep02.md ＋ timetable-addendum.md
- 声（51行＋カウント、wav 53本）: production/ep02/voice/
- モーション一式: reports/ep02-motion/（01-neck-turn / 02-neck-tilt / 03-mirror-route / 04-shrug / 05-circle-slow、handoff-manifest.json、report.md）
- 首向け・首倒しはユーザー採用済み（reviews/ep02-motion/approval-neck-turn.md / approval-neck-tilt.md）
- 背景・筋肉パネル・テロップ様式は第1本目v3（production/ep01-v3/）の型を流用

## 依頼1: 肩回しの振幅（先に可否判断）
ユーザーが肩回しゆっくり版を見て「稼働量が少なくて動きがわからん」と判定（reviews/ep02-motion/addendum-shoulder-amplitude.md）。基準は「矢印・拡大窓なしでも前回し・後回しの方向が実表示で判別できる」。
- motion3.json のパラメータ曲線スケーリング等、Claudeの手元ツールで振幅拡大と確認クリップ生成が可能か、まず可否を判断して報告してほしい。
- 可能なら: 通常版・ゆっくり版そろえて振幅拡大、コンタクトシート先行＋前回し・後回し各1本の確認クリップ。符号反転候補0件を維持。
- 不可能なら: 組み立て側の補償（拡大窓を寄せる＋方向矢印を大きく）で第2本目を通し、振幅修正はCodex復帰後へ送る。その旨を報告に明記。

## 依頼2: 第2本目の組み立て
- 鏡映し統一（本体も拡大窓も鏡映し、人物レイヤーのみ反転・背景固定、テロップ・カウント・ラベルは反転後に正しい向き）。決定記録: reviews/ep02-zoom-handedness/decision-final.md
- 時刻表案Aどおり約599秒。遷移2.0秒、深呼吸10秒周期、肩回し通常版5秒/周、肩すくめ2セット目6回、腕上げ9回。
- 首区間は補足テロップ常時表示（向ける:「肩は正面のまま、痛くないところまで」／倒す:「手で引っ張らず、痛くないところまで」）。首振幅は拡大窓でも拡大しない。
- アイドル層（まばたき・呼吸）を重ね、完全フリーズを作らない。
- 文字は太いゴシック・大きめ・高コントラスト。カウント数字は右下大きく、声と同期。
- 提出は区間クリップの確認パック形式（変わった区間だけ、見る所を1つ明記）。通しレンダは最終確認で1回だけ。
- 合格断定はしない。最終判定はユーザーの目と耳。

## 報告先
reviews/work-orders/ep02-assembly-claude/review-claude.md に、依頼1の可否判断を先に、工程ごとに結論・数値・証拠パスだけを報告。迷ったら止めて質問1つ。
