# 画像・動画を送って使う

素材はどれも **prepare（準備）→ 送信 → confirm（確定）** の 3 段階で使う。送っただけでは使えない。

## 送り方の選び方

使えるツールは接続のしかたで変わる。**ツール一覧に出ているものから選ぶ。**

| 状況 | 画像 | 動画 |
|---|---|---|
| ツール一覧に `get_local_image_info`・`get_local_video_info` が出ている（ローカルの proxy でつなぎ、アップロード用フォルダーを設定した環境） | `get_local_image_info` → prepare → `upload_local_image` | `get_local_video_info` → prepare → `upload_local_video` |
| MCP Apps 対応のアプリで、利用者が会話の中でファイルを選ぶ | `open_image_upload`（引数なし）→ prepare → `open_image_upload(upload_id)` | `open_video_upload`（引数なし）→ prepare → `open_video_upload(upload_id, expected_sha256)` |
| 上のどちらも無い（ChatGPT・claude.ai のコネクタなど）で、ファイルの中身を読める | prepare → `upload_image(upload_id, data=標準Base64)`。署名 URL（`signed_url`）に PUT できない環境も同じ | prepare → `upload_video_chunk`（分割） |

どれも使えないときは、利用者に Web の画面から素材を登録してもらう。

ローカル用のツールが一覧に無い環境で、proxy の導入やフォルダーの設定を利用者に勧めない。その環境で使える送り方を選ぶ。

## 署名 URL に PUT できないとき

prepare は期限付きの署名 URL（`signed_url`）も返す。指定されたヘッダー付きで PUT しても送れるが、署名 URL へ PUT できない環境（ChatGPT など）では、作業環境が外のネットに出られず、署名 URL（`storage.googleapis.com`）の名前解決に失敗して PUT できない。その後に confirm を呼んでも、素材が届いていないので失敗する。

**署名 URL へ PUT できない環境（ChatGPT など）では、PUT せずに `upload_image(upload_id, data=標準Base64、10 MiBまで)` で画像を送る。** MCP だけで渡せる。

- `upload_id` は prepare が返したもの。prepare をやり直さず、同じ upload ID で送る（やり直すと素材が二重にできる）
- `data` は元の画像ファイル（PNG・JPEG・WebP、10 MiB まで）を標準 Base64 にした文字列
- プロジェクトの素材にも、自組織テンプレートの素材（`prepare_template_create`・`prepare_template_update` が返す upload ID）にも使える
- 同じ画像は再送してよい。送ったあとは、元の confirm ツール（`confirm_project_media_upload`・`confirm_template_upload`）に全 upload ID を渡して確定する
- テンプレートの `confirm_template_upload` が `not_uploaded`・`upload_not_ready`・`upload_verification_failed` で失敗したら、`upload_image` で画像を送ってから、**新しい冪等キー**で `confirm_template_upload` をやり直す（同じキーでは前回の失敗結果が返る）
- 動画は `upload_image` では送れない。`upload_video_chunk`（分割）を使う
- PUT できる環境では、従来どおり署名 URL（`signed_url`）へ PUT できる

## 送れるファイル

- 画像：PNG・JPEG・WebP、1 ファイル 10 MiB まで
- 動画：MP4・WebM、1 ファイル 100 MiB まで（独立した動画ブロックは MP4 のみ）
- URL を渡して取り込ませることはできない

## プロジェクトの素材をブロックに置く

1. ファイル名とバイト数を確かめる（`get_local_image_info`、引数なしの `open_image_upload` など）。
2. `prepare_project_media_upload` に `project_id`・`template_id`・`file_name`・`file_size` を渡す。返ってきた `upload_id` を控える。
3. 上の表のどれかで送る。
4. `confirm_project_media_upload` に、prepare で返った upload ID を**すべて**渡して確定する。
5. `set_block_media` でブロックに置く。`layer_image_id` を指定すると 1 つのレイヤーだけ、指定しないと全体を置き換える。全体を置き換えるときは利用者に確認する。
6. 見え方は `update_block_media_fit`（`contain`・`cover`・`fill`）と `update_block_media_position` で直す。外すときは `clear_block_media`。

## 動画だけのブロックを作る

`prepare_video_block` → 送信 → `confirm_video_block_upload`。MP4（100 MiB まで）を使う。

## 動画を送るときの注意

- `open_video_upload` を引数なしで開くと、ファイル名・形式・サイズ・`sha256` が返る。prepare の後、その `sha256` を `expected_sha256` に渡して、**同じ動画**を選んでもらう。
- `upload_local_video` は `complete=false` の間、返ってきた `next_offset` を `offset` に入れて続けて呼ぶ。
- `upload_video_chunk` は 512 KiB ずつ（最後は残り全部）、元の動画のバイト位置 `offset` と、動画全体の `sha256`（小文字 16 進 64 桁）を付けて順番に送る。途中で切れたら、最後に受け付けられた位置から同じ動画で続ける。
- `upload_video_restart_required` が返ったら、元の動画と `sha256` を確かめ、同じ upload ID で先頭から送り直す。
- 受付の期限が切れたら、元の prepare を**同じ入力・同じキー**で呼び直すと期限が延びる。prepare をやり直して素材を二重に作らない。

## 画像を送るときの注意

- 結果が分からないときは、同じ upload ID と同じ画像で送り直してよい。
- HTTP 429 が返ったら、`Retry-After` の秒数を待ってから同じ ID と画像で送り直す。
- 会話の中で生成した画像は、いったん利用者の手元に保存してもらってから選んでもらう。
