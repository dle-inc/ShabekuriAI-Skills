---
name: shabekuri-ai
description: しゃべくりAI の MCP（顧客用接続）を使って、台本からキャラクターがしゃべる動画を作る・直す・書き出すときに使う。プロジェクト作成、台本・発話・字幕・ポーズの編集、カット割り、画像・動画素材の送信と配置、プレビュー、動画出力、完成動画のコマ確認、自組織テンプレートの管理を扱う。「しゃべくりAI」「Shabekuri」の名前や get_creation_readiness などのツール名が出たら読む。
license: MIT
---

# しゃべくりAI MCP で動画を作る

しゃべくりAI の MCP ツールを、予期した順番・確認のしかたで使うための手順書。
ツールそれぞれの引数はツールの説明（schema）に従う。このファイルは「どの順番で」「どこで利用者に確認するか」を決める。

## まず守ること

1. **この接続に出ているツールだけを使う。** ブラウザやログイン済みの画面から内部 API を直接呼ばない。必要なツールや権限が無い工程は、利用者にそう伝えて止まる。ツール一覧に出ていても、ロールによっては呼ぶと拒否されるものがある（[権限の違い](#ロールと接続で権限が変わる)）。
2. **最初に `get_creation_readiness` を呼ぶ。** 契約・キャラクター・音声・テンプレート・素材の不足が分かる。不足があれば制作を始めず、何が足りないかを利用者に伝える（契約・プランは管理画面で準備してもらう）。
3. **ID を取り違えない。** 組織キャラクター ID（`list_characters` の組織側 ID）とマスターキャラクター ID は別物。
   - 組織キャラクター ID：`create_project`（`organization_character_id`、`character_slots`）、`create_script_blocks`、`add_block`、`update_block_speaker`、`prepare_video_block`
   - マスターキャラクター ID：`get_character`、`list_character_poses`、`check_ng_words`。**組織キャラクター ID を渡すと `object_not_allowed` で拒否される。** 拒否されたら、`list_characters` で取ったマスター側の ID に替えて呼び直す。
   - Web で作ったプロジェクトは、編集画面の URL `/client/projects/{id}` の数字が ID。
4. **schema に `idempotency_key` があるツールでは、毎回付ける。** 新しい操作には新しいキー、同じ操作の再送には同じキーと同じ入力を使う（確認トークン付きの実行は新しい操作ではなく、影響確認と同じキーを使う）。`idempotency_key` が無いツール（`cancel_job`、`upload_image` などの送信ツール）には付けない（余計な引数は拒否される）。詳しくは [references/safety-and-retry.md](references/safety-and-retry.md)。
5. **失敗や「結果不明」を自動でやり直さない。** `get_job` で状態と残っている ID を確かめ、利用者に報告してから、指示を受けて必要な箇所だけ直す。プロジェクトを作り直したり、音声生成・出力を繰り返したりしない（課金が重なる）。
6. **schema に `confirmation_token` があるツールは 2 段階で呼ぶ。** token を付けずに呼ぶ 1 回目では何も変わらず、影響と `confirmation_token` が返る（キーは新しい操作なら新しいキー）。影響を利用者に見せて了承をもらってから、**同じキー・同じ入力**に token を付けて呼び直す。token は 15 分以内に 1 回だけ使える。**変更は 1 件ずつ「影響確認 → 承認 → 実行」を最後まで済ませてから次へ進む**（まとめて影響確認すると、2 件目以降は `confirmation_changed_review_required` になる）。期限切れや `confirmation_changed_review_required` のあとは、今の状態を読み（プロジェクトの編集は `get_project`）、**新しいキーで**影響確認からやり直す（同じキーでは失敗が続く）。
7. **公開範囲・シリーズ・承認の条件を、制作の都合で勝手に変えない。**

## 確認のしかたはツールで 2 種類ある

| 種類 | ツール | 呼び方 |
|---|---|---|
| 1 回目で影響が返る（`confirmation_token` あり） | 削除・変更・確定系：`update_*`、`delete_*`、`set_block_media`、`clear_block_media`、`reorder_blocks`、`split_section`、`apply_section_cuts`、`create_script_blocks`、`confirm_*`、`prepare_template_update`、`archive_template` | token なしで呼び、返った影響を利用者に見せ、了承後に token 付きで呼ぶ |
| **1 回目で実行される**（token なし） | `create_project`、`render_project`、`add_section`、`add_block`、`prepare_project_media_upload`、`prepare_video_block`、`prepare_template_create`、`cancel_job` | **呼ぶ前に**内容を利用者に伝えて了承をもらう |

特に `create_project`・`render_project` はトークンを使い、呼んだ時点で処理が始まる。「下見のつもりで 1 回呼ぶ」ことをしない。

影響を見せるときは「何が・いくつ・どう変わるか」と「元に戻せるか」を短く伝える。特に注意するもの：

- 削除・全体置換：`delete_section`、`delete_blocks`、`clear_block_media`、`set_block_media`（`layer_image_id` を省くと全体置換）、`archive_template`
- 構図・カットの変更：`update_section_template`、`apply_section_cuts`、`split_section`（外れる素材・BGM がある）
- 音声を作る（トークンを使う）：`create_script_blocks`、`update_speech`
- テンプレートの編集：`prepare_template_update`（`layerImages` を空配列にすると全レイヤーが消える）

## 基本の流れ（台本から動画まで）

| 段階 | 使うツール | 終わったと言える状態 |
|---|---|---|
| 1. 準備の確認 | `get_creation_readiness` → `list_characters` → `list_templates`（必要なら `get_template`・`list_bgms`） | 不足が無く、キャラ・テンプレートが決まった |
| 2. 台本の確認 | `list_character_poses` → `check_ng_words` | NG ワードが無い（あれば利用者と直す） |
| 3. プロジェクト作成 | `create_project` → `get_job` | job が完了し、project・section・block の ID を控えた |
| 4. 編集 | 台本・カット・素材の各ツール（下の表） | 利用者が意図どおりと言った |
| 5. プレビュー | `preview_project`（MCP Apps 対応のアプリのみ） | 音声・字幕・素材を確認した。直したら再読込み |
| 6. 書き出し | `render_project` → `get_job` → `list_artifacts` | 成果物ができ、承認が必要なら承認された |
| 7. 出来上がりの確認 | `get_render_frames` → `get_artifact_download_url` | コマ画像で見切れ・字幕の重なりを確認し、ファイルを保存・再生できた |

段階ごとの細かい手順は [references/create-video.md](references/create-video.md)。

## やりたいこと別のツール

| やりたいこと | ツール | 手順書 |
|---|---|---|
| 複数行の台本を追加して音声を作る | `create_script_blocks` → `get_job` | [script-editing.md](references/script-editing.md) |
| 1 行のセリフを直す | `update_speech` → `get_job` | 同上 |
| 字幕だけ直す（音声はそのまま） | `update_subtitle` | 同上 |
| 話者・ポーズを変える | `update_block_speaker`（の後に `update_speech`）、`update_block_asset`・`update_slot_asset` | 同上 |
| 行を足す・消す・並べ替える | `add_block`、`delete_blocks`、`reorder_blocks` | 同上 |
| カットを割る・構図を変える | `apply_section_cuts`、`split_section`、`update_section_template`、`add_section`、`delete_section` | 同上 |
| プロジェクト名・BGM を変える | `update_project` | 同上 |
| 画像・動画を送ってブロックに置く | `prepare_project_media_upload` → 送信 → `confirm_project_media_upload` → `set_block_media` | [media-upload.md](references/media-upload.md) |
| 動画だけのブロックを作る | `prepare_video_block` → 送信 → `confirm_video_block_upload` | 同上 |
| 自組織のテンプレートを作る・直す | `list_manageable_templates`、`prepare_template_create`・`prepare_template_update` → 送信 → `confirm_template_upload` | [template-management.md](references/template-management.md) |
| 処理を止める | `cancel_job` | [safety-and-retry.md](references/safety-and-retry.md) |

## 接続のしかたで使えるツールが変わる

- **どの接続でも使える**：上の表のツール、`upload_image`（Base64 で画像を送る）、`upload_video_chunk`（動画を分割して送る）
- **MCP Apps 対応のアプリ（Claude Desktop など）だけ**：`preview_project` の再生画面、`open_image_upload`・`open_video_upload` の送信フォーム
- **ローカルの proxy でつなぎ、アップロード用フォルダーを設定した環境だけ**：`get_local_image_info`・`upload_local_image`・`get_local_video_info`・`upload_local_video`。ツール一覧に出ているときだけ使う。出ていなければ別の送り方を選び、proxy の導入を利用者に勧めない

ツール一覧に無いツールは呼ばない。素材の送り方の選び方は [media-upload.md](references/media-upload.md) を見る。

## ロールと接続で権限が変わる

使える操作は、利用者のロール（利用者・組織の管理者など）、つなぎ方（本人のログイン、組織の MCP キー）、組織の設定で決まる。権限はこれから変わることもある。**ロールの名前から、できることを決めつけない。** どのロールでも、次の同じ手順で進める。

- **ツール一覧はロールで絞られない。** 一覧に出ているツールでも、権限が無ければ呼んだときに拒否される。
- **権限が要る工程は、始める前に読み取りのツールで確かめる。** 例えばテンプレートの作成・編集なら、先に `list_manageable_templates` を呼ぶ。拒否されたら、この接続ではテンプレートを管理できない。
- **拒否されたら、別の手段で回り込まない。** 次のことはしない。
  - 同じ操作を別のキーで再送する
  - Web の画面や内部 API を使う
  - 利用者に組織の MCP キーや管理者のアカウントを求める
- **拒否されたら、利用者に次の 3 つを伝える。**
  - 何ができなかったか
  - 権限を持つ人（組織の管理者など）に許可を頼めること
  - 今の権限でできる代わりの方法があれば、その方法
- 管理者のアカウントで頼まれても、ここに書いた顧客用の接続（`/mcp/v1/user`）のツールだけを使う。運営用の接続は、このスキルの対象外。

ふだんの動画制作（プロジェクトの作成・編集、台本、素材、プレビュー、書き出し）は、制作できる利用者ならロールに関係なく使える。拒否されやすいのは、テンプレートの管理（作成・編集・アーカイブ）と、組織全体に影響する操作。

## 長い処理の待ち方

`create_project`・`create_script_blocks`・`update_speech`・`apply_section_cuts`・`render_project` は時間がかかる。返ってきた操作 ID を `get_job` で確認する。

- `accepted`・`running`・`waiting_external`：処理中。利用者に伝えて、間を置いてから確認する。短い間隔で何度も呼ばない。
- `succeeded`：結果に含まれる ID・尺を控える。
- `failed`・`cancelled`・`outcome_unknown`：`error_code`、残っている ID、消費の記録を利用者に伝えて止まる。

## 報告のしかた

作業の区切りごとに、次を短く伝える。

- 何を作った・変えたか（プロジェクト名と ID、変えた行やカット）
- まだ終わっていないこと（音声生成中、承認待ちなど）
- 利用者が次にできること（プレビューする、書き出す、など）
