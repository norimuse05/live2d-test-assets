# dot定期監視の指示（2026-12-15）

dotは1時間ごとにリポジトリを読み取る（せいたろう設定 2026-12-15）。あわせてノリ側の定期監視でも次を確認する。

1. リポジトリをpullし、reviews/ 配下で status: open かつ reviewers に dot を含む brief を探す。
2. そのラウンドの review-dot.md（2以降 roundN-dot.md）が無ければ、dotの1時間ごとの読み取りで拾われる状態にあるか確認する（briefがpush済みであること）。ノリから改めて起動はしない。
3. dotは brief と実素材を自分で読み、回答を自分のファイルに書き込んでノリへ要点を送る。未pushならcommit/pushはノリ。到着したら要点をユーザーへ短く報告する。
4. Claude/Codexの納品で「完了後dot検証」の addendum があるものは、納品到着を合図に、検証対象の素材パスと確認項目を書いた dot 向け brief（status: open、reviewers: [dot]）を同じフォルダに置いてpushする。これがdotへの指示になる。既に同じ検証の brief や review-dot.md があれば重ねて置かない。
5. 対象が無ければ何もしない。ユーザーへは到着・完了時だけ短く報告する。
