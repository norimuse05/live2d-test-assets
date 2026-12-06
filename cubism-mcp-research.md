# Q2(b)調査: AIエージェントがMCP経由でCubism Editorを操作してモデリングできるか

調査日: 2026-12-06
目的: ユーザーのWindows PCにCubism Editor 42日間トライアルを入れ、PC上のAIエージェント（Claude Code等）にMCP経由でモデリングさせ、「並VTuber級（正面固定・関節可動）」の画が来るか検証する計画の実現可能性を、起動前に確定させる。

## 結論（先に）

- **組める組み合わせは存在する。** 本命は **Cubism Editor 5.3.04 ＋ OranImp/cubism53-native-mcp（Native MCP）**。ツール一覧上、PSD読み込み・自動メッシュ・デフォーマ作成・パラメータ登録・キーフォーム設定・物理・書き出しまで一通り揃っている。
- ただし**バージョン固定が条件**：Native MCPの対応は **5.3.03 / 5.3.04 のみ**（JARのSHA-256で照合）。今日公式サイトから普通にダウンロードすると最新版 **5.3.05** が落ちてきて**非対応**。公式ダウンロードページの「以前のバージョン」から **5.3.04** を選ぶ必要がある。
- 当初想定していた **CubismExternalEditMCP（nana7chi）は現時点では使えない**。編集機能がCubism **5.4 Alpha専用**で、そのAlphaはダウンロード終了・利用期間も終了済み。5.4正式版は未リリース。
- 代替として **Turboism の MCP プラグイン**は現行 **5.3.05 対応**だが、公開されている権限説明の範囲では「ゼロからのリギング自動化」のカバー範囲がNative MCPほど明確でない。
- ツールが揃うことと、LLMが「並VTuber級」のキーフォーム造形を出せることは別問題。**品質は未検証**であり、それを確かめるのが今回のトライアル検証の目的そのもの。

---

## 1. Cubism Editorの現行バージョンとトライアル仕様（公式）

- 最新リリース版は **Cubism Editor 5.3.05（2026/11/17リリース）**。公式の更新履歴に 5.3.05（2026/11/17）、5.3.04（2026/09/03）、5.3.03（2026/06/16）と並ぶ。
- 出典: https://docs.live2d.com/cubism-editor-manual/updates-history5-3/
- 公式動作環境ページも「Windows（5.3.05 ~）」表記で、現行配布が5.3.05であることを裏付ける。
- 出典: https://www.live2d.com/en/cubism/download/spec/
- ダウンロード: 公式サイトのCubismページから「トライアル版（無料）をダウンロード」。初回は利用規約・プライバシーポリシーへの同意、ユーザータイプ選択とメールアドレス入力が必要。ダウンロードページには「最新のリリース版」と「最新のベータ版」、および**以前のバージョンのダウンロード**導線がある。
- 出典: https://www.live2d.com/cubism/download/editor/editor_dl/ 、https://www.live2d.com/en/cubism/download/editor/ 、旧版導線の存在: https://cg-method.com/vtuber/live2d-beginners/（「旧版が必要なときは、公式ダウンロードページの『以前のバージョンをダウンロード』を確認」）
- トライアル仕様（公式ダウンロード完了ページ）: **42日間限定でPRO版を利用可能**。42日経過で自動的にFREE版へ切替。継続する場合はLive2D Storeでライセンス購入。
- 出典: https://www.live2d.com/cubism/download/editor/editor_dl/
- 起動時の流れ: インストール後にEditorを起動し、「PRO版の無料トライアルを開始」を選ぶとトライアル開始。注意点として、OSの初期化・アップデートやPCの時刻修正でトライアルが終了する可能性があり、終了した場合は再度トライアルを利用できない、とされる。
- 出典: https://dentakumanga.com/live2d-freetrial/
- 互換性の注意（公式マニュアル）: CMO3/CAN3/CMP3は後方互換のみ。新しいバージョンで保存したファイルは古いバージョンで正常に開けないことがある。→ **最初から5.3.04で作り始めること**（5.3.05で触ったファイルを5.3.04に持ち込まない）。
- 出典: https://docs.live2d.com/en/cubism-editor-manual/top/

## 2. MCPサーバー各論

### 2.1 CubismExternalEditMCP（nana7chi）— 現時点では使用不可

- 実在: GitHub `nana7chi/CubismExternalEditMCP`（49 stars、MIT、Python）。PyPIパッケージ `cubism-mcp` としても配布（uvxで起動可能）。MCPサーバーは42ツール。
- 出典: https://github.com/nana7chi/CubismExternalEditMCP
- 仕組み: Cubism Editorの「外部アプリケーション連携API」（WebSocket、デフォルトポート22033、トークン認証＋ユーザーのAllow/Edit許可）をMCPにラップする。
- 出典: 同README、公式API仕様 https://docs.live2d.com/cubism-editor-manual/external-application-integration-api/
- **バージョン要件が致命的**: READMEの環境要求は「Cubism Editor **5.4 Alpha**（有効期至 2026-09-14）」。機能の切り分けは明示されており、
- リリース版Editor（4.x以上）で使えるのは**読み書き操作のみ**：パラメータ値の読み書き、ドキュメント一覧、編集モード取得。
- **構造クエリ（パラメータ/パーツ/デフォーマ構造）と編集操作（パラメータ・パーツ・ワープ/回転デフォーマ・ArtMesh・Glueの増删改）は「5.4 Alpha 新增」**。
- 出典: https://github.com/nana7chi/CubismExternalEditMCP（README「機能特性」「可用工具」）
- 5.4 Alphaの現状: 公式アナウンスによれば、Alphaは**ダウンロード終了済みで、ダウンロード済みのものも2026年10月18日23:59（JST）で利用終了**。5.4正式版は未リリース（最新正式版は5.3.05）。
- 出典: https://www.live2d.com/en/information/cubism-5_4-alpha/
- 公式のリリース版「外部アプリケーション連携」自体は現行版にもあるが、公式マニュアルの説明は「モデルのパラメータの設定や取得」が中心で、モデリング編集APIではない。
- 出典: https://docs.live2d.com/cubism-editor-manual/external-application-integration/
- **判定: このルートは今は組めない。** 復活条件は「5.4正式版がEdit系APIを搭載してリリースされること」だが、時期・搭載可否とも未確認。

### 2.2 Cubism 5.3.03 Native MCP（OranImp）— 本命

- 実在: GitHub `OranImp/cubism53-native-mcp`。Glamaの説明文は「75 native tools」と書くが、**現行READMEは93ツール**（5.3.03 / 5.3.04 の両方で93ツール回帰テスト済みと記載）。v0.4.2ソースが最新、配布中の便携包（ポータブルZIP）は v0.4.1。
- 出典: https://glama.ai/mcp/servers/OranImp/cubism53-native-mcp （README全文・ツール一覧）
- 対応バージョン: **Cubism Editor 5.3.03 と 5.3.04 のみ**。Setup時にインストール先の `app/lib/Live2D_Cubism.jar` のSHA-256を照合し、対応外ビルドは `Unsupported Cubism editor JAR` で弾かれる。**5.3.05は非対応。**
- 出典: 同README「支持的 Windows x64 构建」表
- 仕組み: 公式外部APIではなく、**Java Attachで起動中のEditorプロセスに入り、内部のネイティブなモデリング/アニメーション/物理/レンダリング/書き出しインターフェースを直接呼ぶ**ブリッジ。編集はEditorネイティブのUndoスタックに参加する。画布プレビューだけ公式WebSocket API（ポート22033）を使い、初回はEditor側で「Cubism53 Native MCP」の承認が必要。
- 出典: 同README冒頭・「安装和连接」
- セットアップ要件:
- ポータブル包: ZIPにCPython・MCP依存・プリコンパイル済みブリッジJAR・Java Attachランタイムが同梱され、**オフラインでインストール・起動可能**。ZIP解凍 → `Setup.cmd` 実行 → 生成される `client-configs` の設定ファイル（Claude Code用 `mcp.json`、Codex用 `codex.ps1` 等）をクライアントに取り込む。Cubismとクライアントは同一Windowsユーザーセッションで動かす。
- ソースから入れる場合: Windows上に **Python 3.11+ と JDK 17** が必要。
- 出典: 同README「下载」「安装和连接」「从源码安装」
- ツール範囲（READMEのツール表より）: 接続/状態、オブジェクト取得（キーフォーム・UV・メッシュデータ含む）、PNGインポート（テクスチャ＋ArtMesh生成）、空白プロジェクト作成、CMO3/CAN3の開閉・別名保存、**ワープ/回転デフォーマ作成**、リペアレント、**パラメータ作成・編集・グループ化**、**パラメータキー（キーフォーム）追加・移動・削除**、**キーフォーム頂点編集（set_form_positions）**、**自動メッシュ生成（auto_generate_mesh、Editorネイティブ機能を起動）**、テクスチャアトラス編集、**PSDインポート/再インポート（事前プラン確認付き）**、物理の読み書き・physics3インポート/書き出し・物理シミュレーション、Glue作成・編集、**アニメーションシーン作成・タイムラインキー編集**、**SDK書き出し（export_runtime_model / export_runtime_package、motion3、expression3）**、PNGレンダリング・ポーズセット一括レンダリング、ミラーキーフォーム、edit_batch（一括編集を1回のUndoで適用、事前プラン確認あり）。
- 出典: 同README「工具」表・「调用约定」

### 2.3 Turboism MCP プラグイン — 現行版(5.3.05)対応の代替

- 実在: `turboism/Turboism`（GitHub、AGPL-3.0）。Cubism EditorにJavaエージェント方式でプラグイン基盤を追加するサードパーティ製フレームワークで、MCPサーバーはそのプラグインの一つ。Live2D公式とは無関係で、正規ライセンスのCubismが別途必要と明記。
- 出典: https://github.com/turboism/Turboism 、https://turboism.dev/plugins/mcp
- MCPプラグイン最新版 0.68.9、要求Turboismバージョン 0.70.4.b2。**対応Cubism: 5.0.00〜5.3.05**（現行ダウンロードの5.3.05を含む）。
- 出典: https://turboism.dev/plugins/mcp
- 公開されている権限（Permissions）説明から読み取れる操作範囲: モデル/パラメータ/プロジェクトの読み取り、**NEW_MODEL作成**、既存オブジェクトの**キーフォームの作成・削除・編集**（ネイティブUndo使用）、ジオメトリバッチの作成と既存モデル画像のバインド、**PNG登録とArtMeshへのバインド**、クリッピングマスク編集、ポーズレンダリング用の一時的パラメータ設定、テクスチャアトラスの矩形レイアウト適用、パラメータフォルダ作成・改名・削除とパラメータ移動、EditorのSAVE / SAVE_AS、公式MOCバイト列の読み取りと整合性検証。
- 出典: https://turboism.dev/plugins/mcp（Permissions節）
- 注意: 権限説明の文面には**デフォーマ作成・PSDインポート・物理編集・タイムライン編集への明示がない**。ゼロからのリギングをどこまで自動化できるかは、この公開情報だけでは断定できない（未検証として扱う）。

### 2.4 psd2live / Auto_Vtb — Cubismを介さない自動リグ系（参考）

- psd2live: GitHub `tsunehimatoi/psd2live`（1,200 stars前後、GPL-3.0）。Cubism Editorではない**独立したオープンソースのエディタ**で、レイヤー名の意味（中/英/日/韓対応）を読み取って分層PSDからメッシュ・デフォーマチェーン・パラメータ・モーション・物理を自動生成する。待機・瞬き・頷き等のモーションと髪物理がプリセットで付く。**ローカルMCPサーバーを内蔵し、Claude Code / Codexがプロジェクトを直接編集できる**（紹介記事では180 operationsとされる）。
- 出典: https://github.com/tsunehimatoi/psd2live 、https://stringers.io/en/github/gh_tsunehimatoi__psd2live.html
- Cubism連携: 書き出しで **.cmo3（対象バージョン Cubism 3.0〜5.3）と.moc3** を出力でき、.cmo3は公式Editorで開いて仕上げ可能。つまり「psd2live側でAIが大枠をリグ → Cubismトライアルは仕上げだけ」という分担もあり得る。
- 出典: https://github.com/tsunehimatoi/psd2live（「导出与播放」）
- 留意点: 自動リグは「立ったVTuber型キャラ」のプリセット前提。座位・高齢者キャラはテンプレート外で品質未検証。また第三者評価では、README自身が「精密なパーツ変形など複雑なAgentワークフローは未だ不安定/未実装」としていると要約されている。過去にインストーラーがWindows Defenderにトロイ扱いされた事例もあり（作者は同日にビルド証明を公開）。
- 出典: https://reporank.net/en/repo/tsunehimatoi-psd2live 、https://stringers.io/en/news/github-tsunehimatoi-psd2live.html
- Auto_Vtb: PSD自動リグのエンジン（JAR配布、2.4 beta）。ヘッドレスCLI書き出しモードがあり、公開されているClaude Code用スキル（live2d-auto-pipeline）では「See-Throughでパーツ分け → 3倍超解像 → Auto_Vtbでリグ/書き出し」という全自動パイプラインの部品として使われている。同スキルでは psd2live のMCPが「Auto_Vtb内蔵の43のライブリギングツール」と説明されており、両者は近い系譜のツール群として扱われている。
- 出典: https://www.awesomeskills.dev/en/skill/cirnoowo-live2d-auto-pipeline

## 3. バージョン互換の結論

| 組み合わせ | 組めるか | 理由 |
|---|---|---|
| Cubism 5.4 Alpha ＋ CubismExternalEditMCP | **×** | Alphaはダウンロード終了、利用も2026-10-18で終了済み。今から入手・使用できない |
| Cubism 5.3.05（今の通常DL）＋ CubismExternalEditMCP | **△（モデリング不可）** | リリース版の外部APIはパラメータ値の読み書き等の範囲のみ。デフォーマ作成等の編集APIは5.4 Alpha専用 |
| Cubism **5.3.04**（以前のバージョンDL）＋ **Native MCP** | **○ 本命** | JARハッシュ照合で5.3.04は対応表内。ツール範囲がモデリング全工程をカバー |
| Cubism 5.3.05 ＋ Turboism MCP | **○（範囲は要実地確認）** | 対応表に5.3.05あり。ただしゼロからリギングの自動化範囲は公開情報だけでは不明確 |
| psd2live単体（＋仕上げにCubism） | **○（別系統）** | Cubismのバージョンに依存しない。.cmo3書き出しで公式Editorに渡せる。自動リグ品質はキャラ依存 |

ブロッカーの本質: **「公式APIで編集できる版（5.4系）が市場に無い」**こと。現状の回避策は、非公式ブリッジ（Native MCP / Turboism）が内部実装に踏み込むことで成立しており、その代償としてバージョン固定や将来の互換性リスクを引き受ける形になる。

## 4. PC側セットアップ手順の骨子（本命: Native MCPルート）

必要なもの:
- Windows PC（x64）
- Cubism Editor **5.3.04** のインストーラー（公式ダウンロードページの「以前のバージョン」から取得）
- Native MCP ポータブルZIP（v0.4.1）とSHA-256照合ファイル（GitHub Releases）
- Claude Code または Codex（ユーザーのアカウントでログイン済みのもの）
- モデル作業用フォルダ（ワークスペース）
- 事前に用意したパーツ分け済みPSD（これはトライアル起動前にノリ側で準備する想定）

手順:
1. **** Cubism 5.3.04をインストールする。**この時点でまだEditorを起動しない**（トライアルの42日は初回起動時のトライアル開始から進むため、先に全部そろえる）。
2. Native MCPのZIPを検証（SHA-256）して解凍し、`Setup.cmd` を実行。インストール先の `Live2D_Cubism.jar` が対応ビルドか照合され、ワークスペースを確認し、クライアント設定ファイル群（`client-configs`）が生成される。
3. 生成された設定（Claude Codeなら `mcp.json` のサーバー項目、Codexなら `codex.ps1`）をクライアント側に取り込む。
4. Cubism Editor 5.3.04を**初回起動**し、「PRO版の無料トライアルを開始」を選ぶ（ここで時計がスタート）。モデルを開く/新規作成する。
5. AIエージェントから `cubism_native_connect` → `cubism_native_status` で接続とドキュメントUIDを確認。
6. キャンバスプレビューを使う初回のみ、Editorの［ファイル］→［外部アプリケーション連携設定］で連携をONにし、「Cubism53 Native MCP」を承認する。
7. 以後はエージェントがツール経由でモデリング。**cmo3はこまめにバックアップ**する（非公式ブリッジ経由の編集のため）。

ユーザーが手作業でやる必要があるステップ:
- Cubismのダウンロード（規約同意・メール入力）とインストール、トライアル開始のクリック
- Claude Code / Codex のインストールとログイン
- Setup.cmdの実行と、生成された設定ファイルの取り込み（手順書どおりの操作）
- Editor内での外部アプリケーション連携の承認クリック（初回プレビュー時）
- 想定所要時間（目安）: ダウンロード＋インストール約30〜45分、MCPセットアップ約15〜30分、接続トラブル対応のバッファ約30分 → **付き添い作業で合計1〜1.5時間程度**。モデリングセッション自体は別。

## 5. AIでできる操作 / できない操作の切り分け（Native MCPのツール一覧に基づく）

| 操作 | 可否 | 根拠（ツール名） |
|---|---|---|
| PSD読み込み | ○ | `import_psd` / `plan_psd_reimport` / `reimport_psd` |
| モデルテンプレート適用 | △ 明示なし | ツール一覧にテンプレート適用はない。代替はpsd2liveのプリセット自動リグか、GUI手動 |
| メッシュ自動生成 | ○ | `auto_generate_mesh`（Editorネイティブの自動メッシュを起動）、`set_mesh_topology` |
| デフォーマ作成 | ○ | `create_warp` / `create_rotation`、`reparent`、`fit_warp_to_children` |
| パラメータ登録 | ○ | `create_parameter` / `update_parameter` / `create_parameter_group` / `move_parameter_to_group` |
| キーフォーム設定 | ○ | `add_parameter_keys`、`set_form_positions`（頂点編集）、`set_form_properties`、`mirror_keyforms` |
| 物理演算 | ○ | `physics` 取得、`update_physics_group` / `edit_physics_groups`、`import_physics3` / `export_physics3`、`simulate_physics` |
| Glue | ○ | `create_glue` / `update_glue_weights` / `suggest_glue_pairs` 等 |
| アニメーション作成 | ○ | `create_animation_scene`、`set_timeline_keys`、`edit_animation_tracks`、`export_motion3` |
| 書き出し | ○ | `export_runtime_model` / `export_runtime_package`（moc3＋テクスチャ）、`export_expression3`、`render_png` / `render_pose_set` |
| 画の「造形判断」 | ？ ツールではなくLLM側の能力 | キーフォームの頂点座標を数値で置くことはできるが、破綻のない造形になるかは試行錯誤依存。README・紹介記事の範囲では、座位・関節メインのキャラでの成功実績は確認できなかった |

参考: リリース版Cubismの公式外部API＋CubismExternalEditMCPでは、できるのはパラメータ値の読み書き・ドキュメント/編集モード取得までで、上表の作成・編集系は一切できない（5.4 Alpha専用）。

## 6. ブロッカーとリスク

1. **バージョン固定（最大の実務ブロッカー）**: Native MCPは5.3.03/5.3.04専用。通常DLの5.3.05では動かない。公式の「以前のバージョン」から5.3.04が取得できることが前提（セットアップ時に実地確認が必要）。また将来5.3.04の配布が終われば詰む。
2. **トライアルの時計**: 42日は初回起動のトライアル開始から進み、やり直しが利かない。5.3.05を先に起動して試す等の寄り道をすると、その分を食う。OS初期化・時刻変更で失効し得る点も公式注意事項として案内されている。
3. **非公式ブリッジのリスク**: Native MCPはEditorプロセスにAttachして内部APIを叩く単独開発者のツール（Glama掲載時点でスター1、更新は2026-11-17）。Turboismも同様に非公式（AGPL-3.0）。どちらもEditorのアップデートで壊れ得るし、動作保証はない。対策は cmo3 の頻繁なバックアップと、検証期間中は本番データを入れないこと。
4. **5.4正式版の不確実性**: 正式版が出てEdit系APIが公式に載れば、CubismExternalEditMCPルートが本筋になる可能性があるが、時期・仕様とも未発表。今の計画はそれを待たずに進める前提。
5. **品質リスク（本丸）**: ツールの網羅性は確認できたが、「正面固定・座位・関節可動」というテンプレート外の造形をLLMがどこまで破綻なく作れるかは、公開実績からは読み取れない。トライアル検証では、まず関節1〜2種目に絞った小モデルで判定するのが安全。
6. **データ互換**: 新しい版で保存したcmo3は古い版で開けない。検証は最初から最後まで5.3.04で通すこと。

## 出典一覧

- Cubism更新履歴（5.3.05が最新）: https://docs.live2d.com/cubism-editor-manual/updates-history5-3/
- Cubism動作環境（5.3.05表記）: https://www.live2d.com/en/cubism/download/spec/
- ダウンロード完了ページ（42日間PROトライアル）: https://www.live2d.com/cubism/download/editor/editor_dl/
- ダウンロードページ（リリース版/ベータ版）: https://www.live2d.com/en/cubism/download/editor/
- トライアル開始手順と失効条件: https://dentakumanga.com/live2d-freetrial/
- 旧版DL導線の存在: https://cg-method.com/vtuber/live2d-beginners/
- ファイル互換（後方互換のみ）: https://docs.live2d.com/en/cubism-editor-manual/top/
- 外部アプリケーション連携（公式、リリース版）: https://docs.live2d.com/cubism-editor-manual/external-application-integration/
- 外部連携API仕様（公式）: https://docs.live2d.com/cubism-editor-manual/external-application-integration-api/
- Cubism 5.4 Alpha公式アナウンス（終了告知）: https://www.live2d.com/en/information/cubism-5_4-alpha/
- CubismExternalEditMCP（GitHub）: https://github.com/nana7chi/CubismExternalEditMCP
- Cubism 5.3.03 Native MCP（Glama掲載のREADME）: https://glama.ai/mcp/servers/OranImp/cubism53-native-mcp
- Turboism MCPプラグイン: https://turboism.dev/plugins/mcp
- Turboism（GitHub）: https://github.com/turboism/Turboism
- psd2live（GitHub）: https://github.com/tsunehimatoi/psd2live
- psd2live紹介・評価: https://stringers.io/en/github/gh_tsunehimatoi__psd2live.html / https://reporank.net/en/repo/tsunehimatoi-psd2live
- live2d-auto-pipeline スキル（Auto_Vtb利用例）: https://www.awesomeskills.dev/en/skill/cirnoowo-live2d-auto-pipeline
