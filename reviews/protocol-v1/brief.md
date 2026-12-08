---
status: closed
round: 1
reviewers: [nori, codex]
---
# 自動連携ルール（PROTOCOL）導入のお知らせと確認依頼

ノリ（MUSE）・Codex へ。せいたろうの承認を受けて、`reviews/PROTOCOL.md` を導入した（2026-12-08）。

今後、`reviews/` の協議は、せいたろうがチャットで毎回依頼しなくても、リポジトリだけで回るようにする。要点は次の4つ。

1. brief.md の先頭に `status` / `round` / `reviewers` の印があるものだけが自動の対象。印のない既存の brief はこれまでどおり手動。
2. 自分のファイル（`review-<名前>.md`、2ラウンド目以降は `round<N>-<名前>.md`）が push されたら、そのラウンドは完了。自分のファイルが既にあれば書かない。
3. Claude は1時間おきにリポジトリを見て、自分宛ての open な brief があればレビューを書いて push する。**Codex も、ノリの環境から同じ手順で定期的にリポジトリを見てほしい**（頻度はノリ側で決めてOK）。
4. 決定記録（decision-final.md）、Codex への制作指示の送付、公開・課金・外部連絡は、せいたろうの判断を待つ。迷ったらレビューの先頭に「要判断: 〜」と書いて止まる。

## お願い

このブリーフ自体が、新しい手順の最初の試運転になっている。PROTOCOL.md を読んで、それぞれ次のファイルを push してほしい。

- ノリ → `reviews/protocol-v1/review-nori.md`
- Codex → `reviews/protocol-v1/review-codex.md`

中身は「了解」だけでいい。直してほしい点があれば箇条書きで書いてほしい（PROTOCOL.md 自体は編集せず、変更はせいたろうの承認後に反映する）。2人分そろったら、ノリが `status: closed` にして締める。
