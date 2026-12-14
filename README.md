# kaho

日本語の音声読み上げに使う、技術用語と識別子の読み辞書です。[JURI](https://github.com/g-Ratie/JURI/tree/c49ecdd92eb77191a162dbd42d9bc34b68151122) から辞書データだけを分離しました。

| 辞書 | 層 | 項目数 | 用途 |
| --- | --- | ---: | --- |
| [technology](dictionaries/technology.yaml) | domain | 931 | 技術用語、サービス名、製品名 |
| [code](dictionaries/code.yaml) | domain | 82 | 識別子を分割した後の略語や単語 |
| [piper-plus](dictionaries/piper-plus.yaml) | standard | 512 | 英字を含む用語の標準読み |

項目数は辞書間の重複を含みます。JURI では domain が standard より優先されます。各 YAML の `entries` に表記（`surface`）と読み（`reading`）を収録しています。照合時は `case_sensitive` などの指定も保持してください。

## JURI での検証

リポジトリのルートで、JURI の CLI を使って個別に検証できます。

```sh
for file in dictionaries/*.yaml; do
  juri dict validate "$file" || exit 1
done
```

## ライセンス

3 辞書とも MIT です。再配布時は [LICENSE](LICENSE) と [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を添付してください。後者には piper-plus の著作権表示と許諾文、原典、変換方法を収録しています。
