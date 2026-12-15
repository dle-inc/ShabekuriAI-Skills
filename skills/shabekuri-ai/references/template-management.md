# 自組織テンプレートの管理

テンプレート（構図）の作成・編集・アーカイブができるかは、ロール・つなぎ方・組織の設定で決まる（2026 年 12 月時点では、組織でテンプレート管理が許可されていて、組織の MCP キーか、組織の管理者が本人のログインで許可した接続のときだけ）。

**始める前に `list_manageable_templates` を呼んで確かめる。** 拒否されたら、この接続では管理できない。作業を止めて、利用者に次のどちらかを選んでもらう。

- 組織の管理者に許可を頼む
- 制作用の一覧（`list_templates`）にある既存のテンプレートで作る

一覧は見られても、アーカイブなど一部の操作だけ拒否されることがある。そのときも同じように扱う。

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
3. 新しいファイルがあれば、返った `upload_id` を使って送る（送り方は [media-upload.md](media-upload.md)）。upload ID は、背景・レイヤーの素材ごと、サムネイルを付けたときはサムネイルの分も返る。**全部**を送る。署名 URL（`signed_url`）へ PUT できない環境（ChatGPT など）では、返された `upload_id` と画像の標準 Base64（10 MiB まで。PNG・JPEG・WebP）を `upload_image(upload_id, data)` に渡して送る。PUT できる環境では従来どおり PUT でよい（[署名 URL に PUT できないとき](media-upload.md#署名-url-に-put-できないとき)）。
4. **`confirm_template_upload` で確定する。** 返った upload ID を**すべて**渡す（サムネイルの分も）。prepare と同じキーでつなぐ。schema に `confirmation_token` があれば、token なしの 1 回目は影響が返るだけで確定しない。影響を利用者に見せて、了承後に同じキー・同じ入力に token を付けて呼び直す。
   - **確定しない限り素材は読めない。** 送っただけだと、プレビューで背景が出ず、編集画面が「プロジェクト準備中」のままになる。
   - 署名 URL へ PUT できず `not_uploaded`・`upload_not_ready`・`upload_verification_failed` で失敗したら、`upload_image(upload_id, data=標準Base64、10 MiBまで)` で画像を送ってから、**新しい冪等キー**で `confirm_template_upload` をやり直す（同じキーでは前回の結果が返る）。
5. 新しいファイルが無ければ、prepare だけで完了する。
6. **確定を確かめてから次へ進む。** `get_manageable_template` で、すべてのレイヤー素材が読める状態か確かめる。確かめるまで、そのテンプレートで `create_project`・`update_section_template`・`apply_section_cuts` を呼ばない。

## 直す

1. `get_manageable_template` で今の設定を取る。
2. `prepare_template_update` を呼ぶ前に、`layerImages` の扱いを確認する：
   - 省略：今のレイヤーをそのまま残す
   - 配列を渡す：レイヤー全体をその配列で置き換える
   - 空配列：**全レイヤーを消す**
3. 同じレイヤー `id` で `assetId`・`fileIndex` を省くと、保存済みの素材をそのまま使う。素材の URL を入れ直す必要はない。
4. 素材を最新版にしたいときは、`assetId` を明示して選び直す。
5. 使用中のテンプレートは変えられない項目がある。返ってきた影響を利用者に見せてから確定する。
6. 新しいファイルがあれば、送って `confirm_template_upload` で確定する（上の「作る」の 3〜4 と同じ。upload ID はすべて渡し、token の 2 段階も同じ）。確定したら `get_manageable_template` で確かめる。

## 確定がエラーになったとき・素材が読めないとき

- 「未確定の素材がある」といったエラーが返ったら、**prepare をやり直さない**（素材が二重にできる）。エラーに出ている素材名・upload ID を控え、同じ upload ID で `confirm_template_upload` を呼ぶ。送信が済んでいない素材は、先に送る。
- エラーの内容が分かりにくいときは、`get_manageable_template` で今の素材の状態を読み、利用者には「どの素材（名前・レイヤー）が未確定か」「次に何を呼ぶか」を伝える。
- 「プロジェクト準備中」のまま・背景が出ないという報告があったら、まず対象のテンプレートで `confirm_template_upload` が済んでいるかを疑う。

## 使わなくなったテンプレート

`archive_template` で自組織の候補一覧から外す。作ったプロジェクトや素材は残る。実行前に対象を利用者に確認する。
