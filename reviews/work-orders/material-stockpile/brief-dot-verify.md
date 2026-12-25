---
status: open
reviewers: [dot]
---

# dot検証依頼: 素材の作り置き P0 棚卸し（Claude納品、2026-12-25）

納品: reports/stockpile/README.md（既存65本の棚卸し＋P1仕様表案、commit e88287e）
発注: reviews/work-orders/material-stockpile/brief.md、addendum-go.md（せいたろう「作り置きで進める。dot案12本中心」）
決定: reviews/material-menu-20261225/decision-final.md（Cubism購入せず、トライアル期限2027-01-17前に作り置き、dot案最大12本中心、既存再利用部品化優先）
addendum-dot-verify.md の指示: 「素材一覧と仕様適合を確認」

## 検証対象
- reports/stockpile/README.md
- reports/stockpile/manifest-existing.json（65本の SHA256・解像度・fps・実コマ数・秒数・最初/最後のコマ差・待機 idle-loop-8s との差）
- reports/stockpile/list.txt、reports/stockpile/inventory.py
- reports/stockpile/stills/contact-1.jpg、contact-2.jpg、contact-3.jpg（各素材の 0・1/4・1/2・3/4・最後のコマ）

## 確認項目（実素材・実ファイルで）
1. 素材一覧: manifest の65本が実ファイルと一致するか（件数・パス・秒数・コマ数）。一覧から漏れている既存素材、逆に実在しないものがないか。
2. 継ぎ目の判定: README の区分（そのまま待機とつながる／in/out でつながる／別モデル・別画面／使えない）が、待機との差の数値とコンタクトシートの実画で裏付けられるか。とくに「再レンダ不要」とした素材が本当に待機と継ぎ目なくつながるか。
3. 使えない素材: ep01 05_forward_raise（白背景・題名焼き込み）を P1 で新規に作る判断が妥当か。ほかに使えない／要注意の素材が隠れていないか（骨盤の小窓焼き込み、膝の側面モデル切り替え含む）。
4. 深呼吸の注意点: ep02 breath-10s の止め約2.6秒（上がり0〜3.7秒、止め3.7〜6.3秒、下がり6.3〜9.7秒）の実測と、「自然な呼吸の声に合わせて使い、4吸6吐を強いる台本にしない」運用が妥当か。
5. P1仕様表（案8本: 足元・膝の寄り2048×5、前上げ1080p×3）: dot案・決定（最大12本中心、既存再利用優先）に適合しているか。秒数・画角・位相合わせ・静止画先行の進め方に不足や無駄がないか。12/28〜1/4 の書き出し前に直すべき点があれば指摘してください。

回答は同フォルダ review-dot.md に書いてください。
