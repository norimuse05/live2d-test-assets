---
status: open
reviewers: [dot]
---

# dot検証依頼: 前上げ既存40秒版からの切り出し候補（Claude納品、2026-12-25）

納品: reports/stockpile/frontraise-from-ep01v3/（commit f762b39）
発注: reviews/work-orders/material-stockpile/addendum-frontraise.md（「前上げ既存40秒版切り出し検証を先に」、dot推奨）
addendum-dot-verify.md の指示: 「素材一覧と仕様適合を確認」
納品READMEの明記: 「mainに置くが、チャンネル用は dot 検証後」

## 検証対象
- reports/stockpile/frontraise-from-ep01v3/README.md
- reports/stockpile/frontraise-from-ep01v3/forward-raise-in-3s-1080p.mp4（元 5.0〜8.0秒、90コマ）
- reports/stockpile/frontraise-from-ep01v3/forward-raise-6s-1080p.mp4（元 8.0〜14.0秒、180コマ）
- reports/stockpile/frontraise-from-ep01v3/forward-raise-out-3s-reversed-1080p.mp4（in の逆再生、90コマ）
- reports/stockpile/frontraise-from-ep01v3/contact.jpg、in0-vs-ep03-idle.png
- 元素材: reports/ep01-v3-retiming/stage03-render/segments/05_forward_raise.mp4（40秒・1200コマ）

## 確認項目（実素材・実ファイルで）
1. 周期: forward-raise-6s が前上げ1周期として成立するか。最初と最後のつながり（README実測 平均差0.151）、繰り返し再生時の段差、赤が画面右になっているか（人物帯 x=520〜1400 の鏡映しが正しいか）。
2. in: 終わり→周期の頭のつながり（実測0.048）。手が太ももから体の横へ約0.7秒で移る速さが、声の「腕を下ろして」の後に置く運用で不自然でないか。
3. out（逆再生）: 周期の終わり→頭のつながり（実測0.155、最大17）。逆再生によるまばたきの逆転など、目立つ不自然さがないか。元の out（約0.4秒で手が太ももへ跳ぶ）を使わない判断が妥当か。
4. 待機との接続: ep03 idle-loop-8s との輪郭1〜2pxずれ（平均差1.2、最大115）を0.3秒の溶かしでつなぐ運用が妥当か。実コマで境目が目立たないか。
5. 結論の妥当性: この候補で前上げの新規 Cubism 書き出し3本（P1の6〜8）が不要になるか。チャンネル用に使ってよいか、直すべき点があれば指摘してください。

回答は同フォルダ review-dot-frontraise.md に書いてください。
