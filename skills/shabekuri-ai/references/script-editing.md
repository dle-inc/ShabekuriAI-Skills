# 台本・カットの編集

更新系のツールはすべて `idempotency_key` が必要。確認が必要なツールは、最初の呼び出しで影響と `confirmation_token` が返るので、利用者の了承をもらってから同じキー・入力に token を付けて呼び直す。複数の変更は 1 件ずつ、「影響確認 → 承認 → 実行」を最後まで済ませてから次へ進む。期限切れ・状態変化で止まったときのやり直しは [safety-and-retry.md](safety-and-retry.md) に従う。

## 今の状態を知る

- `get_project`：プロジェクト全体（セクション・ブロックの並び）
- `get_section`：1 つのセクション
- `list_project_media`：プロジェクトの素材

編集の前に今の状態を読み、変える対象の ID を確かめる。推測した ID を使わない。

## 複数行の台本を追加する

`create_script_blocks` を使う。

- 入力：対象の `section_id`、挿入位置 `start_num`（1 始まり）、台本の `lines`
- 各行に、組織キャラクター ID と発話を入れる。必要ならポーズ ID・字幕・`slot`（1〜4、複数キャラのセクションで話者の位置）も入れる
- 1 回で最大 100 行
- 先に `check_ng_words` を通しておく
- 音声を作るのでトークンを使う。token なしの 1 回目で影響を受け取り、了承をもらってから token 付きで呼ぶ
- 返った操作 ID を `get_job` で確かめると、行ごとのブロック ID・尺（秒）・結果が分かる
- 途中で失敗した行があれば、結果と残っている ID を照らし合わせ、失敗した行だけを利用者に伝えて直す

## 1 行だけ直す

| 直したいもの | ツール | 注意 |
|---|---|---|
| セリフ（音声も作り直す） | `update_speech` | 字幕も一緒に変えられる。`get_job` で音声の完了を確かめる |
| 字幕だけ | `update_subtitle` | 音声は変わらない。`text` は渡せない |
| 話者 | `update_block_speaker` | これだけでは音声は変わらない。続けて `update_speech` で音声を作る |
| ポーズ | `update_block_asset`（ブロック）・`update_slot_asset`（スロット） | ID は `list_character_poses` から取る |

`update_speech` で NG ワードが見つかると、`get_job` の結果に `error_code`（`ERR_TTS_NGWORD` または `ERR_TTS_GENERATED_NGWORD`）と検出された語が入る。利用者と言い換えを決め、**新しいキー**で `update_speech` を呼ぶ。

## 行を足す・消す・並べ替える

- `add_block`：空のブロックを足す。セリフと音声は続けて `update_speech` で入れる
- `delete_blocks`：消す前に、消える行と素材を利用者に確認する
- `reorder_blocks`：同じプロジェクトの中で並べ替える

## カットと構図

- **複数のカットをまとめて割る**：`apply_section_cuts`
  - 元のセクションと、各カットの「先頭ブロック ID とテンプレート ID の組」を再生順に渡す
  - 1 件目には元のセクションの先頭ブロックを指定する
  - 新しく使うテンプレートは、そのカットで話す・映るキャラ全員に対応している必要がある
  - 最大 100 行
  - 構図が変わると外れる素材があるので、返ってきた影響を利用者に見せてから確定する
- **1 か所で割る**：`split_section`
- **構図を変える**：`update_section_template`。素材・BGM・スロットが外れることがあるので確認してから実行する
- **セクションを足す・消す**：`add_section`、`delete_section`（消す前に含まれる行と素材を確認する）

## プロジェクト名と BGM

`update_project` は `name`・`bgm_id`・`bgm_volume` を**すべて**渡す。

- そのままにしたい値は、今の値を渡す（`get_project` で取る）
- BGM を外すときは `bgm_id: null`
- `bgm_volume: null` は「未設定」になるので、音量を保ちたいときは今の値を渡す
