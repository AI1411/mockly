# mockly

手元の JSON ファイルから、開発用のモック API を起動します。フロントエンドの開発中に、データのある画面や読み込み中の表示、通信エラー時の挙動を試すためのツールです。

## インストール

Apple Silicon 搭載の macOS 15 以降に対応しています。ビルドには Xcode Command Line Tools が必要です。

```sh
brew install ai1411/tap/mockly
brew test ai1411/tap/mockly
```

Homebrew が Python 3.13 を管理し、Blood 0.0.26 はビルド時だけ使用します。

<details>
<summary>ソースから開発する場合</summary>

Blood 0.0.26 と Python 3.13 を用意し、リポジトリ直下で実行します。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make check
```

</details>

## 拡張機能

`./mockly api.yaml` は OpenAPI 3 の静的 GET パスで、200 の application/json の example を返します。外部参照と YAML エイリアスには対応しません。アクセスログは標準エラーに出力します。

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

- [x] ファイル名をリソース名として使い、一覧取得と ID 指定の取得に対応する
- [x] 追加・更新・削除をメモリ上に反映し、再起動時に元の JSON から読み直す
- [x] `--delay` で応答の遅延、`--error-rate` でエラーの発生確率を指定できるようにする
- [x] リクエスト履歴の表示と OpenAPI 定義の読み込みに対応する

## 設計と実装タスク

[要件定義](docs/requirements.md) · [詳細設計](docs/design.md) · [Issue 一覧](https://github.com/AI1411/mockly/issues)

P0 は初版、P1 は追加機能です。

<a name="tasks"></a>

| 優先度 | 要件 | タスク | 先行要件 |
| --- | --- | --- | --- |
| P0 | [R01](docs/requirements.md#r01) | [#1 JSON の読み込みとリソース定義の検証を実装する](https://github.com/AI1411/mockly/issues/1) | なし |
| P0 | [R02](docs/requirements.md#r02) | [#2 一覧と詳細の GET エンドポイントを提供する](https://github.com/AI1411/mockly/issues/2) | R01 |
| P0 | [R03](docs/requirements.md#r03) | [#3 メモリ上の POST・PUT・DELETE を実装する](https://github.com/AI1411/mockly/issues/3) | R02 |
| P0 | [R04](docs/requirements.md#r04) | [#4 遅延と確率的なエラー応答を実装する](https://github.com/AI1411/mockly/issues/4) | R02 |
| P1 | [R05](docs/requirements.md#r05) | [#5 リクエスト履歴を標準エラーに記録する](https://github.com/AI1411/mockly/issues/5) | R02 |
| P1 | [R06](docs/requirements.md#r06) | [#6 OpenAPI の応答例から GET ルートを生成する](https://github.com/AI1411/mockly/issues/6) | R02 |

## 操作例

### 起動時に使えるエンドポイントと試し方を表示する

```sh
mockly users.json
```

JSON の一覧・詳細・更新用の経路と、読み取り用 curl 例を表示する。

### 待受ポートの変更と自動割り当てに対応する

```sh
mockly users.json --port 0
```

指定したポートで起動し、0 の場合はOSが割り当てた実際のURLを表示する。

### サーバーを起動せず定義ファイルを検証する

```sh
mockly users.json --check
```

通常起動と同じ検証で有効な件数または経路数を表示し、待受を開始せず終了する。

### 遅延とエラー率の指定ミスを個別に説明する

```sh
mockly users.json --delay 500 --error-rate 10
```

不正な引数名ごとに期待する範囲と 500ms や 0.1 などの修正例を示す。

### 失敗したリクエストだけをログに表示する

```sh
mockly users.json --log errors
```

4xx と 5xx のみを標準エラーに出し、通常の全件ログに戻せる。
