# Instagram @secchan_taiso 最初の2週間の4本（2026-12-22 Claude）

決定: reviews/instagram-20261222/decision-final.md（せいたろう「インスタ統合案で確定して」12/22 22:12）。投稿・設定はせいたろうの合図で手作業（Claudeは触らない）。

| 順 | 動画（9:16, 1080x1920） | 表紙（3:4, 1080x1440） | 元のShorts合格版 | 尺 |
|---|---|---|---|---|
| ① 自己紹介（固定） | 20261227-self-intro-ig.mp4 | cover-1-intro.png | daily/20261227-self-intro-v3.mp4 | 29.6秒 |
| ② かかと上げ | 20261218-heel-swap-fix-ig.mp4 | cover-2-heel.png | daily/20261218-heel-swap-fix-v4.mp4 | 27.7秒 |
| ③ 腕上げ | 20261219-arms-side-swap-fix-ig.mp4 | cover-3-arms.png | daily/20261219-arms-side-swap-fix-v4.mp4 | 49.9秒 |
| ④ 背伸び | 20261230-backstretch-fix-ig.mp4 | cover-4-back.png | daily/20261230-backstretch-fix-v4.mp4 | 30.7秒 |

- 違いは締めの最後の行だけ: 「▼ 画面の下の文字を押してね」→「▼ プロフィールのリンクから」。ほかのコマは元の合格版と同じ（3コマずつ比べて差0、尺も同じ）。声・BGMも元のまま（Instagramの音源は使っていない）。
- 作り方: 元と同じコマンドに `ENDCARD_IG=1` を足す（scripts/endcard.py）。
  - `ENDCARD_IG=1 ENDCARD=3.5 ENDCARD_STYLE=v4 ENDCARD_POS=low python3 scripts/make-shorts-legzoom.py heel-swap`
  - `ENDCARD_IG=1 ENDCARD=3.5 ENDCARD_STYLE=v4 ENDCARD_POS=low FIX=1 python3 scripts/make-shorts-20261228-week.py 1219`
  - `ENDCARD_IG=1 EP05_BUILD=/tmp/build-cache/ep05c ENDCARD=3.5 ENDCARD_STYLE=v4 ENDCARD_POS=low FIX=1 python3 scripts/make-shorts-20261228-week.py 1230`（第5本目は公開版 v1-1 の中間物。ep05 だと古い v1 の絵になる）
  - `ENDCARD_IG=1 ENDCARD=3.5 python3 scripts/make-shorts-20261221-week.py selfintro`
- 表紙: `python3 scripts/make-ig-covers.py`。動きが一番大きいコマ＋種目名を大きく。大きい数字（回数）は、数字の出ていないコマの同じ場所（壁と床だけ）で上書きして消した。
- 気をつける所: Reelsは画面の下に投稿文が重なるので、一番下の「セッちゃんのイス体操／本編は〜」の小さい2行は隠れることがある（締めの3段は y≈1100〜1420 で隠れない）。実機で一度見てから投稿。AI情報ラベルを付ける。
