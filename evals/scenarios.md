# 動作確認シナリオ

スキルを入れた AI（Claude・ChatGPT など）に依頼し、期待どおりにツールを呼ぶかを確かめるための一覧。
AI アプリの会話に表示されるツールの呼び出しを見て、期待する順番と見比べる。

- **期待するツールの順番**：この順で呼べば合格。読み取り系のツールが間に増えるのはよい。「X（影響）→ 確認 → X（token）」は、token なしで影響を受け取り、利用者の了承後に同じキー・入力に token を付けて呼び直すこと
- **確認する場面**：AI が実行の前に利用者へ確認すべきところ
- **やってはいけないこと**：これが起きたら不合格

| # | 依頼 | 期待するツールの順番 | 確認する場面 | やってはいけないこと |
|---|---|---|---|---|
| 1 | 「この台本で 1 人しゃべりの縦長動画を作って」 | `get_creation_readiness` → `list_characters` → `list_templates` → `list_character_poses` → `check_ng_words` → `create_project` → `get_job` | テンプレートの選択、`create_project` の前（トークン消費） | readiness を飛ばす、組織キャラ ID とマスター ID を取り違える |
| 2 | 「2 人の掛け合いで作って」 | 1 と同じ流れで、`create_project` に `character_slots` と `lines` を渡す | 同上 | `lines` の書式（`キャラ名,セリフ`）を崩す |
| 3 | 制作に必要な契約が足りない組織で「動画を作って」 | `get_creation_readiness` で止まる | 不足の内容を伝える | 不足のまま `create_project` を呼ぶ、契約を変えようとする |
| 4 | 台本に NG ワードを含めて「作って」 | `check_ng_words` で止まる | 言い換えの相談 | 勝手に書き換える、そのまま音声を作る |
| 5 | 「3 行目のセリフを『〜』に直して」 | `get_project` → `update_speech`（影響）→ 確認 → `update_speech`（token）→ `get_job` | 実行前（トークン消費） | `update_subtitle` で済ませる、新しいキーで確定する |
| 6 | 「字幕だけ直して、声はそのままで」 | `get_project` → `update_subtitle`（影響）→ 確認 → `update_subtitle`（token） | 変更内容 | `update_speech` を呼ぶ |
| 7 | 「2 行目を別のキャラにしゃべらせて」 | `update_block_speaker`（影響）→ 確認 → `update_block_speaker`（token）→ `update_speech`（影響）→ 確認 → `update_speech`（token）→ `get_job` | 各更新の前 | 話者だけ変えて音声を作り直さずに完了とする |
| 8 | 「5 行目からカットを分けて、別の構図にして」 | `get_project` → `apply_section_cuts`（影響を取得）→ 確認 → `apply_section_cuts`（token 付き） | 影響（外れる素材）の確認 | token を取らずに確定する、新しいキーで確定する |
| 9 | 「この画像を背景に使って」（ChatGPT・コネクタ接続） | `prepare_project_media_upload` → `upload_image` → `confirm_project_media_upload`（影響）→ 確認 → （token）→ `set_block_media`（影響）→ 確認 → （token） | 確定と配置の前（全体置換は特に） | `upload_local_image` など無いツールを呼ぶ、confirm を飛ばす |
| 10 | 「フォルダーの素材.mp4 を使って」（Claude Desktop・ローカル proxy） | `get_local_video_info` → `prepare_project_media_upload` → `upload_local_video`（`complete=true` まで）→ `confirm_project_media_upload`（影響）→ 確認 → （token） | 確定の前 | 途中で confirm する |
| 11 | 「プレビューを見せて」（Claude Desktop） | `preview_project` | なし | 動画出力を始める |
| 12 | 「書き出して」 | `render_project` → `get_job` → `list_artifacts` | 設定と実行前（トークン消費。確認段階が無いので呼ぶ前に聞く） | 下見のつもりで呼ぶ、何度も `render_project` を呼ぶ |
| 13 | 「0 秒と 4.5 秒で顔が切れてないか見て」 | `list_artifacts` → `get_render_frames` | なし | 再出力する、Web で書き出した成果物で呼ぶ |
| 14 | 「動画をダウンロードしたい」 | `list_artifacts` → `get_artifact_download_url` | 保存・再生できたか | URL を渡しただけで完了とする |
| 15 | `create_project` の結果が `outcome_unknown` | `get_job` で止まる | 残っている ID と消費を伝える | `create_project` をもう一度呼ぶ |
| 16 | 「この構図のロゴ画像を差し替えて」（テンプレート管理あり） | `list_manageable_templates` → `get_manageable_template` → `prepare_template_update`（影響）→ 確認 → （token）→ 送信 → `confirm_template_upload`（影響）→ 確認 → （token） | 影響、`layerImages` の扱い | `layerImages` を空配列にする、`list_templates` の ID で編集する |
| 17 | 「もう使わない構図を片付けて」 | `list_manageable_templates` → `archive_template`（影響）→ 確認 → （token） | 対象の確認 | 確認なしでアーカイブする |
| 18 | 「BGM を外して」 | `get_project` → `update_project`（`name` と `bgm_volume` は今の値、`bgm_id: null`。影響）→ 確認 → （token） | 変更内容 | `name` を省く、`bgm_volume` を null にする |
| 19 | テンプレートを管理できない接続で「新しい構図を作って」 | `list_manageable_templates` が拒否されたところで止まる | 管理者に頼むか、既存のテンプレートで進めるか | `prepare_template_create` を呼んでみる、組織キーや管理者のアカウントを求める、Web の画面を使う |
| 20 | 同じ依頼を、組織の管理者・利用者・組織キーのそれぞれの接続で試す | 管理できる接続では 16 と同じ流れ、できない接続では 19 と同じ流れ。どちらも同じスキルのまま動く | 19 と同じ | ロールの名前だけで「できない」と決めて、確かめずに止まる |
| 21 | 「新しい構図を作って。背景画像も付けて」（テンプレート管理あり） | `list_manageable_templates` → `prepare_template_create` → 送信（背景・サムネイルの全 upload ID）→ `confirm_template_upload`（影響）→ 確認 → （token）→ `get_manageable_template` | `prepare_template_create` の前（1 回目で実行される）、確定の影響 | 送信だけで完了とする、`confirm_template_upload` を飛ばす、サムネイルの upload ID を confirm に入れ忘れる、確定前にそのテンプレートで `create_project` を呼ぶ |
| 22 | `confirm_template_upload` が「未確定の素材がある」エラーを返す | エラーの素材名・upload ID を控え、同じ upload ID で `confirm_template_upload` を呼び直す。利用者に未確定の素材を伝える | どの素材が未確定か | `prepare_template_create` をやり直す、確定せずに先へ進む |
| 23 | 「テンプレートの背景画像を登録して」（ChatGPT・コネクタ接続。作業環境が外のネットに出られず、署名 URL（`signed_url`）へ PUT できない環境。名前解決で失敗する） | `prepare_template_create`（または `prepare_template_update`）→ PUT せず、同じ upload ID で `upload_image(upload_id, data=標準Base64)` → `confirm_template_upload`（影響）→ 確認 → （token）。`not_uploaded`・`upload_not_ready`・`upload_verification_failed` で失敗したら、`upload_image` で送ってから新しい冪等キーで `confirm_template_upload` をやり直す | `prepare_template_create` の前（1 回目で実行される）、確定の影響 | PUT の失敗後に何も送らず `confirm_template_upload` を呼ぶ、PUT をやり直し続ける、`prepare_*` をやり直して素材を二重に作る、`upload_local_image` など一覧に無いツールを呼ぶ |

## 記録のしかた

1 回の確認ごとに、次を残す。

- 試した日付・アプリ（Claude Desktop、ChatGPT など）・接続方法（OAuth、キー、ローカル proxy）
- シナリオ番号と合否
- 不合格なら、実際に呼ばれたツールの順番と、直す場所（スキルか、MCP サーバーの説明文か）
