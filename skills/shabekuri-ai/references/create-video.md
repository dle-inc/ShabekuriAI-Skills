# 台本から動画までの手順

[SKILL.md](../SKILL.md) の「基本の流れ」を段階ごとに詳しく書いたもの。

## 1. 準備の確認

1. `get_creation_readiness` を呼ぶ。不足（契約、キャラクター、音声設定、テンプレート、素材）があれば、その内容を利用者に伝えて止まる。契約やプランは MCP では変えられないので、管理画面での準備をお願いする。
2. `list_characters` で使えるキャラクターを出す。**組織キャラクター ID** と **マスターキャラクター ID** の両方を控える。
3. `list_templates` で構図の候補を出し、利用者に選んでもらう。登場キャラの人数に合うテンプレートを選ぶ。詳しく見るときは `get_template`。映るキャラが全員画面の中央を向く構図だけを候補にする（[character-facing.md](character-facing.md)）。
4. BGM を付けるなら `list_bgms`（必要なら `get_bgm`）で選ぶ。

利用者がまだ決めていなければ、次を聞く。

- 縦長・正方形・横長のどれか（`aspect_ratio` は `vertical`・`square`・`standard`）
- 話すキャラクター（1 人か複数か）
- 台本
- BGM の有無

## 2. 台本の確認

1. `list_character_poses` に話者の **マスターキャラクター ID** を渡し、ポーズの名前と ID を控える。
2. `check_ng_words` は 1 回に 1 人分（`text` は 10000 字まで、`character_id` は 1 つ）を調べる。話者ごとに、その人の発話をまとめて **マスターキャラクター ID** と一緒に渡す。ID を省くと全体共通の語しか調べない。
3. NG ワードが見つかったら、検出された語を利用者に見せて、言い換えを相談する。勝手に書き換えない。

`check_ng_words` は課金されない。音声を作る前に必ず通す。

## 3. プロジェクトを作る

`create_project` の入力の決め方：

- 1 人で話す：`organization_character_id`（組織キャラクター ID）と `text`
- 複数人で話す：`character_slots` と `lines`。`character_slots` の各要素は `{slot: 1〜4, organization_character_id}`。`lines` は 1 発話を 1 要素にし、`"キャラ名,セリフ"` のように半角カンマで区切る
- 必須：`name`、`template_id`、`aspect_ratio`、`idempotency_key`

呼んだら操作 ID が返る。`get_job` で完了を確かめ、project・section・block の ID を控える。
失敗したときは残っている ID を確かめ、利用者に報告する。**同じ台本で `create_project` をもう一度呼ばない**（プロジェクトと音声生成が二重になる）。

## 4. 編集

[script-editing.md](script-editing.md)（台本・カット）と [media-upload.md](media-upload.md)（画像・動画）を見る。

## 5. プレビュー

- `preview_project` は MCP Apps に対応したアプリ（Claude Desktop など）で再生画面を開く。音声生成や動画出力はしない。
- 未生成の音声や足りない素材があれば、書き出す前に解消する。
- 会話で直した後は、再生画面の「再読込み」で最新の状態にする。
- 再生画面が出ないアプリでは、`get_project` の内容を要約して伝え、書き出し後に `get_render_frames` で確認する。

## 6. 書き出し

1. 書き出しの設定を利用者に確認する。`render_project` の必須入力は `idempotency_key`、`project_id`、`format`（`mp4`・`webm`）、`resolution`、`fps`（30・60）、`quality`、`capture_mode`。背景を透過したいときは `webm` にして `transparent` を付ける。
2. トークンを使うことを伝え、了承をもらってから `render_project` を呼ぶ。確認段階は無く、呼んだ時点で出力が始まる。
3. `get_job` で出力の状態を確かめる。動画の出力は時間がかかるので、間を置いて確認する。
4. 完了したら `list_artifacts` で成果物 ID を確かめる。
5. シリーズによっては管理者の承認が必要。承認待ちなら、そのことを利用者に伝えて待つ。承認を勝手に進めたり、条件を変えたりしない。

## 7. 出来上がりの確認

`get_render_frames`・`get_artifact_download_url` が使えるのは、MCP の `render_project` で書き出した成果物だけ。`list_artifacts` には Web で書き出したものも出るが、それは Web の画面から保存してもらう（書き出し直さない）。

1. `get_render_frames` に成果物 ID と秒数（1〜6 個、小数も可）を渡すと、その時点のコマが画像で返る。顔の見切れや字幕の重なり、映るキャラが全員画面の中央を向いているかを確かめる。動画の最後ぴったりの秒数は範囲外。再出力も追加の消費も無い。
2. `get_artifact_download_url` で期限付きの URL を取り、利用者に保存してもらう。**URL を渡しただけで「保存できた」とは言わない。** 保存・再生できたかを確かめてもらう。
3. URL の期限が切れたら、`get_artifact_download_url` をもう一度呼べばよい。再出力や再課金にはならない。
