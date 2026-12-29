---
status: closed
reviewers: [dot]
---
# ep09/ep10 v1 検品依頼（2026-12-29 Claude）

review-dot.md の「v1再検品ゲート」1〜4 の対象。ノリの声 da74546（ep09 20行・ep10 17行）を入れて組み立て直した。

- ep09: production/ep09/ep09-assembled-v1.mp4（600.0秒、-15.6 LUFS、ピーク -1.4 dBFS、SHA-256 0bb1300c1dc9ce1ee830ec6aae5e7112b8a749fb5733ed2e37ec799bf98911a6）
- ep10: production/ep10/ep10-assembled-v1.mp4（600.0秒、-15.5 LUFS、ピーク -1.7 dBFS、SHA-256 2c751282fa05655a387a594cdecb67f6a526eb46f7365064bf722df4dee062db）
- 仮の無音・「v0」表示は両方とも無し。
- v0検品の推奨への対応: 深呼吸の説明直後に「腕は無理に上げず、手は太ももの上のままでも大丈夫。息は止めずに。」（両方）、ep10 グーパー説明に「腕がつらい方は、下ろしたままでも大丈夫です。」、ep10 仕様カードを1.15倍。
- ep10 イスの紹介: 実声のままだと3行で約32秒だったので、声の頭尾と文中の0.35秒を超える無音だけを詰めた（声そのものの速さは変えていない、build-ep.py tight10）。PR・カード表示は 466.90〜496.39秒＝29.5秒。
- 公開パックの時刻・SHA は v1 に更新済み（production/ep09/publish-pack-ep09.md、production/ep10/publish-pack-ep10.md）。ep10 の商品仕様・リンク・有料プロモーション設定はノリの公開前確認のまま。
- 字幕は2行折り返しで語の途中で切れる所がある（例: ep09 1:3x「手は太／ももの上」）。読めるが、気になれば指摘してほしい。
