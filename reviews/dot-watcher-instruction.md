# dot定期監視の指示（2026-12-15）

dotは定期読みをしない。ノリ側の定期監視（30分おき）で次を確認し、該当があればdotを起動する。

1. リポジトリをpullし、reviews/ 配下で status: open かつ reviewers に dot を含む brief を探す。
2. そのラウンドの review-dot.md（2以降 roundN-dot.md）が無ければ、dotを起動する。渡すのは brief のパスだけ。「リポジトリ見て」でよい。
3. dotは brief と実素材を自分で読み、回答を自分のファイルに書き込んでノリへ要点を送る。commit/pushはノリ。
4. Claude/Codexの納品で「完了後dot検証」の addendum があるものは、納品到着を合図にdot検証を起動する。
5. 対象が無ければ何もしない。ユーザーへは到着・完了時だけ短く報告する。
