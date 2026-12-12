# Claudeへの実装作業引き継ぎ

2026-12-12、ユーザーから「引き継いだ」との報告あり。制作担当はClaudeへ移管済み。Codexの定期監視はPAUSEDで、制作は行わない。

現在の引き継ぎ正本は **[HANDOVER-claude.md](HANDOVER-claude.md)**。Codex側の経過・接続設定・補助コード・失敗回避を補足として **[技術記録一式](handoffs/claude-2026-12-11/README.md)** に保存。

最初に **[12月12日の移管後状態](handoffs/claude-2026-12-11/LATEST_STATUS.md)** を読む。肩回し×3修正版は既にユーザー採用済みで、古い未着手キューを再実行しない。

- [移管時点の作業キュー](handoffs/claude-2026-12-11/STATE_AND_QUEUE.md)
- [MCP接続と操作ノウハウ](handoffs/claude-2026-12-11/OPERATIONS.md)
- [制作経過](handoffs/claude-2026-12-11/HISTORY.md)
- [ファイルとコード](handoffs/claude-2026-12-11/FILE_MAP.md)
- [開始指示の文例](handoffs/claude-2026-12-11/GO_PROMPT.md)

資料は12月11日の移管準備時点を記録し、12月12日に保存したもの。GO待ち・接続失敗・キューは当時の状態であり、Claudeの現在の作業や最新のユーザー指示を上書きしない。再開モデルは最新Claude報告から確認する。旧スクリプトを無検査で再実行せず、R7原本や既存報告を上書きしない。
