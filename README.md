# kaho

日本語の音声読み上げに使う、技術用語と識別子の読み辞書です。YAML形式で配布しており、TTSエンジンや特定のアプリケーションを使わずに利用できます。

| 辞書 | 層 | 内容 |
| --- | --- | --- |
| [technology](dictionaries/technology.yaml) | domain | 技術用語、サービス名、製品名 |
| [code](dictionaries/code.yaml) | domain | 識別子の略語や単語 |
| [piper-plus](dictionaries/piper-plus.yaml) | standard | piper-plus由来の英字を含む用語 |

kahoは辞書データを提供します。文章の分割、単語の照合、置換、音声合成は利用側で行ってください。

## 辞書への参加

1語から追加・修正のプルリクエストを歓迎します。[投稿ガイド](CONTRIBUTING.md) に、編集するファイルの選び方と記入例があります。読み方に迷ったら [Issue](https://github.com/g-Ratie/kaho/issues/new/choose) で相談できます。

## 辞書の形式

各ファイルは `name`、`layer`、`version`、`license` などのメタデータと、項目のリスト `entries` を持ちます。

```yaml
name: example
layer: domain
version: 1.0.0
license: MIT
entries:
  - surface: GitHub
    reading: ギットハブ
    case_sensitive: true
  - surface: example
    reading: イグザンプル
    aliases: [Example]
```

各項目の `surface` は表記、`reading` は読みです。どちらも必須の空でない文字列です。`aliases` は同じ読みに対応する別表記の配列、`case_sensitive` は大文字と小文字を区別するかを示す真偽値です。省略した場合は `false` として扱えます。

`layer` は辞書の分類です。複数辞書に同じ表記がある場合は、利用側で `domain` を `standard` より優先できます。対象文字列の切り出し、単語境界、衝突時の扱いは利用側の実装に委ねられます。別表記や大小文字の区別を利用する場合も、利用側でそれぞれを実装してください。

## 検証

Python 3.12 を用意し、リポジトリのルートで実行します。

```sh
python -m pip install -r requirements.txt
python tools/validate.py
```

`dictionaries/` 以下のYAMLを読み込み、構文、[スキーマ](dictionary.schema.json)、重複キー、表記と別表記の競合を検査します。GitHub Actionsでもpush、プルリクエスト、手動実行時に同じ検査が動きます。

## ライセンスと出典

辞書はMITライセンスです。再配布時は [LICENSE](LICENSE) と [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を添付してください。出典、元データのバージョンと第三者の著作権表示は後者に記載しています。
