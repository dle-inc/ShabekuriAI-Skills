# 自組織テンプレートの管理

テンプレート（構図）の作成・編集は、**組織でテンプレート管理が許可されていて**、組織の MCP 専用キー、または OWNER がテンプレート管理を許可したログイン（OAuth）接続でつないでいるときだけ使える。使えないときはツールが権限エラーを返すので、管理者に許可をお願いするよう利用者に伝える。

## 制作用の一覧と管理用の一覧は別

- `list_templates`・`get_template`：制作に使えるテンプレート
- `list_manageable_templates`・`get_manageable_template`：自組織が作った非公開テンプレート（キャラが足りないもの・割り当てが外れたものも含む）

編集するときは管理用の一覧から ID を取る。

## 作る

1. `prepare_template_create` に canvas・字幕・レイヤーを渡す。作ったテンプレートは自組織用・非公開になる。
2. レイヤーの素材の指定：
   - 登録済みのキャラ素材：`type=image` で `assetId` を指定する（連番素材は先頭のコマが静止画になる）
   - 新しい画像・動画：`fileIndex` を指定し、ファイル名とバイト数を `layer_image_file_names`・`layer_image_file_sizes` に同じ順で入れる
   - URL は指定できない
3. 新しいファイルがあれば、返った `upload_id` を使って送る（送り方は [media-upload.md](media-upload.md)）。
4. `confirm_template_upload` に、返った upload ID を**すべて**渡して確定する。prepare と同じキーでつないでいること。
5. 新しいファイルが無ければ、prepare だけで完了する。

## 直す

1. `get_manageable_template` で今の設定を取る。
2. `prepare_template_update` を呼ぶ前に、`layerImages` の扱いを確認する：
   - 省略：今のレイヤーをそのまま残す
   - 配列を渡す：レイヤー全体をその配列で置き換える
   - 空配列：**全レイヤーを消す**
3. 同じレイヤー `id` で `assetId`・`fileIndex` を省くと、保存済みの素材をそのまま使う。素材の URL を入れ直す必要はない。
4. 素材を最新版にしたいときは、`assetId` を明示して選び直す。
5. 使用中のテンプレートは変えられない項目がある。返ってきた影響を利用者に見せてから確定する。
6. 新しいファイルがあれば、送って `confirm_template_upload` で確定する。

## 使わなくなったテンプレート

`archive_template` で自組織の候補一覧から外す。作ったプロジェクトや素材は残る。実行前に対象を利用者に確認する。
