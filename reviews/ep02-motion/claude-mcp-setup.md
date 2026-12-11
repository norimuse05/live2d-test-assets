# Claude（Cowork）へCubism MCPを繋ぐ手順メモ

作成: ノリ、2026-12-11。Codex停止（12/15火曜まで）の代替として、Claudeに自宅PCのCubismをMCP経由で操作させるための準備メモ。実施は2026-12-11夜、自宅PCでユーザーが行う。

## 前提
- Cubism Editor 5.3.04 固定（5.3.05はMCP非対応）。Native MCPは OranImp/cubism53-native-mcp v0.4.1、Codexが使っていたものと同じ。
- ClaudeはCowork（PC上のデスクトップ）。ローカルMCPに届くのはPC上で動くClaudeだけ。

## 手順
1. Coworkの設定に「コネクタ」「MCP」等の項目があるか確認する。
   - ある場合: Codexが使っていたMCPサーバーの起動コマンド／設定をそのまま追加する（設定の所在はCodex側の構成ファイル。分からなければ cubism53-native-mcp のREADMEの起動方法を使う）。
   - ない場合: 同じPCにClaude Codeを入れ、`.mcp.json`（またはユーザースコープ設定）に同じサーバーを追加する。Claude CodeはMCP対応が標準。
2. Cubism Editor 5.3.04を起動した状態でClaudeを起動し、MCPツール一覧にCubism系ツールが見えるか確認する。
3. 接続確認は読み取りだけの操作から（現在のモデル名・パラメータ一覧の取得など）。R7原本は開いても保存しない。
4. 繋がったら、まず `HANDOVER-claude.md` と `reviews/work-orders/ep02-assembly-claude/brief.md` を読ませる。
5. 最初の実作業は肩回しの振幅拡大（`reviews/ep02-motion/addendum-shoulder-amplitude.md`）。静止画先行、動画は最終候補だけ、符号反転候補0件、合格断定なし・最終判定はユーザーの目。

## 注意
- レンダ節約: 仕様を決めてからレンダ。全体再レンダ禁止、同じ条件の再レンダ禁止。
- R7原本は編集しない。作業はコピーに対して行い、工程ごとにcommit/push。
- 公開・外部送信は自動で行わない。
