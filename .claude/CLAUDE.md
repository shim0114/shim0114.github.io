# このリポジトリについて

Yuta Oshima の個人サイト(al-folio、Jekyll)です。サイトと CV の更新は Claude が担当しています。

## 論文を追加・変更するとき

論文の情報は次の 3 か所にあります。1 か所を変えたら、ほかもそろえてください。

1. `_bibliography/papers.bib`: サイトの Publications に出ます。`selected={true}` を付けたものは About にも出ます。
2. `_cv/cv.tex`: CV のソースです。
3. `assets/pdf/YutaOshima_CV.pdf`: サイトから配っている CV です。`_cv/cv.tex` をコンパイルして差し替えます。

### papers.bib

- 新しい論文はファイルの先頭に追加します。Publications は `kind` ごとにまとまり、その中ではファイルに書いた順に並びます。
- 会議論文は `@inproceedings` にして、`abbr={ICLR 2027}` のように略称と年、`booktitle={International Conference on Learning Representations (ICLR)}` のように「正式名称 (略称)」、`year` に会議の年、`kind={Conference}` を書きます。
- プレプリントは `@misc`、`abbr={Preprint}`、`kind={Preprint}` です。
- ティザー画像は `assets/img/publication_preview/` に置き、`preview={ファイル名}` で指定します。
- NeurIPS や ICLR のように OpenReview で公開されている論文は、`url` に OpenReview のフォーラムのリンクを入れます。
- ダウンロード数のバッジ(`impact_badge={160K+ downloads on Hugging Face}`)の数字は、サイトをビルドするたびに `huggingface` のリンク先の累計ダウンロード数に置き換わります(`_plugins/huggingface-downloads.rb`)。上から 2 桁だけ残して切り捨てます(168,231 なら 160K+)。bib に書いた数字は、取得に失敗したときに出る予備です。バッジのリンク先は `impact_url` で、本人がダウンロード数を見ている Model Pulse のページにしています。

### About ページ

- 研究テーマの後ろの `[NeurIPS 2025, WACV 2027]`(`_pages/about.md` の `theme-works`)は、論文へのリンクです。selected の論文は `href="#bibtex のキー"` で指しています。ここから指している論文を selected から外したり、キーを変えたりするときは、ここもそろえてください。リンクの文字はバッジと同じ会議名と年にします。
- selected の論文がすべてここに載るわけではありません。ICLR 2024 WS は、selected には入れますが、ここには足しません(本人の希望)。
- selected にない論文を指すときは(いまは WACV 2027 と、VIF-Bench の `Preprint`)、Publications ページの項目(`/publications/#bibtex のキー`)にリンクし、論文のタイトルを `data-title` に書きます。WACV 2027 は、ここからは指しますが、selected には入れません(本人の希望)。
- カーソルを合わせたときの動きは `assets/js/research-threads.js`、見た目は `_sass/_research_threads.scss` です。
- カーソルを合わせたときは、段落の下に論文のタイトルを出すだけにします。下の論文に色を付けるなどの演出は付けません(本人の希望)。

### CV

- `_cv/` で `make`(中身は `latexmk -pdf cv.tex`)を実行すると `cv.pdf` ができます。これを `assets/pdf/YutaOshima_CV.pdf` にコピーします。2 ページに収まっていることを確認してください。
- 論文は種類ごとに、筆頭著者のものを先、共著を後に並べます。著者名は `Y. Oshima` の形で書きます。
- 学歴・職歴・受賞・査読はサイトの CV ページ(`assets/json/resume.json`)にもあります。CV のその部分を変えたら、こちらもそろえます。
- このリポジトリは公開です。PDF に出さない内容を、コメントアウトして `cv.tex` に残さないでください。

## 進め方

- `main` に直接コミットせず、ブランチを作ってプルリクエストにします。マージは本人が行います。
- コミットメッセージは英語、プルリクエストの説明は日本語で書きます。
