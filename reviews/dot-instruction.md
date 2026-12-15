# dotへの指示（リポジトリ書き込み）

リポジトリ: https://github.com/norimuse05/live2d-test-assets
ローカル: ~/workspace/rev2d-test/assets-repo

1. 1時間ごとにリポジトリを読み取る。`git pull --no-rebase` で最新にする。
2. reviews/ 配下で status: open かつ reviewers に dot を含む brief.md を探す。
3. そのラウンドの自分の回答ファイル（review-dot.md、2以降 roundN-dot.md）が無ければ、briefと実素材を読んで回答をそのファイルに書き込む。
4. 書き込んだら commit して push する。コミットメッセージは `<topic>: dot round<N> review`。push前に再度 pull --no-rebase する。
5. 他者のファイルは編集しない。自分のファイルだけ書く。
6. 対象が無ければ何もしない（空コミット禁止）。
7. 判断が要る点は回答の先頭に「要判断: 〜」と書く。公開・お金・外部送信はしない。
