---
reviewer: claude
---
# 素材一括制作 Claude 着手メモ

brief の「仕様決めてからレンダ」に合わせて、書き出しは素材メニュー会議（reviews/material-menu-20261225）の決定を待つ。既存素材の一覧（実測の秒数・入り/戻り・寄りの有無）と新規の優先順は、会議の review-claude.md 1〜3章にある。ここではそれを仕様の土台として使う。

決定が出たら、次の順で進める。

1. 1行1本の仕様表 spec.md をここに置く。中身は動き・秒・左右・背景・解像度・ファイル名。
2. 静止画を先に、reports/stockpile/stills/ に出す。
3. せいたろうの PC で Remote Control を使い、Cubism で書き出す。固まらないよう間隔を空け、こまめに別名で保存する。
4. reports/stockpile/ に push する。motion3.json と .can3 も一緒に入れる。
5. dot の検証を依頼する（addendum-dot-verify.md）。

例外として、第8本目の「長く吐く深呼吸」だけは 12/28 公開に間に合わせる必要がある。会議の決定前でも、既存の breath-10s の吸い・吐きの配分を測るところまでは進める。→ 測定済み：上がり 3.7 秒・止め 2.6 秒・下がり 3.4 秒で、止めがあるため新規が要る（会議 review-claude.md 2章の1）。
