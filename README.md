# mockly

手元の JSON ファイルから、開発用のモック API を起動します。フロントエンドの開発中に、データのある画面や読み込み中の表示、通信エラー時の挙動を試すためのツールです。

> **開発状況**　[Blood](https://github.com/anomalyco/blood) で実装予定の CLI です。現在は設計段階で、以下のコマンドと出力は完成時のイメージです。

## ユーザー一覧の API を試す

`users.json` にテスト用のデータを用意します。

```json
[
  { "id": 1, "name": "Aoi" },
  { "id": 2, "name": "Ren" }
]
```

```sh
mockly users.json --delay 500ms
```

```text
Listening on http://127.0.0.1:8080
GET /users
GET /users/:id
Delay 500ms
```

別のターミナルから `curl http://127.0.0.1:8080/users/2` を実行すると、約 500 ミリ秒後に次のデータが返る想定です。

```json
{ "id": 2, "name": "Ren" }
```

## 開発計画

- [ ] ファイル名をリソース名として使い、一覧取得と ID 指定の取得に対応する
- [ ] 追加・更新・削除をメモリ上に反映し、再起動時に元の JSON から読み直す
- [ ] `--delay` で応答の遅延、`--error-rate` でエラーの発生確率を指定できるようにする
- [ ] リクエスト履歴の表示と OpenAPI 定義の読み込みに対応する
