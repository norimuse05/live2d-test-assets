---
status: open
round: 1
reviewers: [claude]
---

# ひねりの顔歪み修正（2026-12-12 ユーザー指示「させる」）

調査: research/twist-visual-techniques.md。ユーザー指摘「顔が歪む」。
対象: 第5本目ひねり（reports/ep05-motion/clips/twist-right/left-10s.mp4、モデル secchan_ep05_waist_v6d_pelvisspine.cmo3、R7原本は触らない）。

優先順に適用:
1. 顔を体のひねりワープから切り離す（体Xワープと顔は並列、顔は位置だけ追従、形はAngleX/Y/Zのみ）
2. 顔追従を数コマ遅らせる
3. 前立て中心線の勾配＋カーブ（巻き付き）
4. 襟ぐりの非対称＋首影連動

やらない: 肩ラインの傾き追加（横揺れ読み）、胸腹腰の分割＋描き足し（工数）。
確認は静止画先行（ひねりピーク左右＋正面）、顔幅の圧縮量をpx実測で添える。通ったらクリップ左右10秒。
