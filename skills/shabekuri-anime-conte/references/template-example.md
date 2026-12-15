# テンプレート 1 つ分の例（B のアップ）

`prepare_template_create` に渡す内容の例。`idempotency_key` は別に付ける。

```json
{
  "name": "[作品名]_[題材名]_bUp",
  "slot_count": 2,
  "aspectRatio": "standard",
  "syncedAspectRatios": ["standard"],
  "aspectRatioPositions": {
    "standard": {
      "characterPositions": [
        {"slot": 1, "position": {"x": -3.2, "y": -0.52, "scale": 0.3}, "isMirror": true},
        {"slot": 2, "position": {"x": 0.2, "y": -1.02, "scale": 0.52}, "isMirror": false}
      ],
      "subtitlePosition": {"x": 0, "y": -0.45, "scale": 1.15},
      "layerImagePositions": {"9b1c2f0e-4d7a-4c4e-9a43-2f1d0c6e8b11": {"x": -0.84, "y": 0.19, "scale": 1.9}}
    }
  },
  "layerImages": [
    {"id": "9b1c2f0e-4d7a-4c4e-9a43-2f1d0c6e8b11", "name": "背景", "type": "image", "zIndex": 0, "userEditable": false, "fileIndex": 0}
  ],
  "layer_image_file_names": ["bg.png"],
  "layer_image_file_sizes": [123456],
  "thumbnail_file_name": "thumb.png",
  "thumbnail_file_size": 34567
}
```

- `isMirror` は、元の絵が左向きのキャラの値。元の絵が右向きのキャラは、画面内の slot 2（右に立つ）を `true` にする（[layout.md](layout.md) の「キャラの向き」）。slot 1 は画面の外なので、どちらでもよい。
- レイヤーの `id` は毎回新しい UUID にする。`layerImagePositions` のキーは `layerImages` の `id`。
- `fileIndex` は `layer_image_file_names`・`layer_image_file_sizes` の何番目のファイルかを表す。
- ファイル名とバイト数は、実際に送るファイルと合わせる。
- 引きのテンプレートは、同じ背景画像で `layerImagePositions` を `{x: 0, y: 0, scale: 1}` にし、キャラの位置を引きの値にする（[layout.md](layout.md)）。
