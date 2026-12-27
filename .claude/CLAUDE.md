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
- 映像から作る動くティザーは動画(MP4、H.264、音なし)にします。アニメーション WebP よりずっと小さい容量で、大きくなめらかに見せられます。`sh _teasers/preview_video.sh 元の動画 assets/img/publication_preview/名前` で 3 つの大きさの動画と、読み込むまで出す静止画を書き出し、`preview_video={名前}` と書きます。`名前-300.mp4` は文字の横(幅 150 px の 2 倍)、`名前-1280.mp4` はスマホ、`名前-1920.mp4` は押して拡大したときに使います。ブラウザは動画を縮めるのが苦手で、大きい動画 1 つで済ませると PC の一覧で線がぎざぎざになります。
- `preview_video` を使うときも `preview` は残します。動画が自動で始まらない環境(省電力モードの iPhone など)で、代わりに出すアニメーション WebP(幅 960 px ほど)です。表示は `_includes/preview_video.liquid` と `assets/js/preview-video.js` で行っています。動画は画面に近づいてから読み込みます。
- Eclipse Tokyo のティザーは、ゲームのリポジトリ(`shim0114/eclipse-tokyo`)の `docs/media/eclipse-tokyo-astra-main-1080p.mp4` の冒頭 12 秒から作りました。動画は上のスクリプトの最後に `12 4` を付けて書き出したもの(全体が激しく動くので圧縮を強めています)、WebP は 960 px、15 fps、品質 66 です。
- WorldPack のティザーは `_teasers/worldpack/` のコードで描いています。見せ方は本人が選んだもので、視点が重なる部分は村だけが昼の明るさになる演出、箱はアレックスです。線の太さも本人が選びました。最初の版と比べて、大きい四角すいは 4 倍、村に立つ小さい四角すいは 4 倍(大きさは 1.3 倍)、経路は 3 倍で、重なりを囲む線だけは最初の版の細さのままです。四角すいの線は、地形に隠れる部分も薄くしません。記憶の四角すいは白で出て、重なりをスキャンし終えると色がつきます。
- 論文リストの画像の幅は、画像と文字が横に並ぶ画面で 150 px、PC では文字の右に 50 px の余白を残します(本人の希望)。`_sass/_base.scss` の `.publications` で指定しています。
- NeurIPS や ICLR のように OpenReview で公開されている論文は、`url` に OpenReview のフォーラムのリンクを入れます。
- ダウンロード数のバッジ(`impact_badge={160K+ downloads on Hugging Face}`)の数字は、サイトをビルドするたびに `huggingface` のリンク先の累計ダウンロード数に置き換わります(`_plugins/huggingface-downloads.rb`)。上から 2 桁だけ残して切り捨てます(168,231 なら 160K+)。bib に書いた数字は、取得に失敗したときに出る予備です。バッジのリンク先は `impact_url` で、本人がダウンロード数を見ている Model Pulse のページにしています。

### About ページ

- 研究紹介の段落(`_pages/about.md` の `research-themes`)は文章だけにします。会議名のリンクや、カーソルを合わせたときの表示は付けません(本人の希望)。
- 段落の中の研究テーマは `<strong>` で囲みます。下線のマーカーは `_sass/_research_threads.scss` で付けています。
- selected に入れる論文と並び順は本人が決めます。いまは AutoRef、WorldPack、MultiBanana、DLBS、SSM(ICLR 2024 WS)の順で、WACV 2027 は入れていません。並びは `papers.bib` に書いた順です。
- 一段落目のインターン先は、CV(`_cv/cv.tex` と `assets/json/resume.json`)の職歴とそろえます。

### CV

- `_cv/` で `make`(中身は `latexmk -pdf cv.tex`)を実行すると `cv.pdf` ができます。これを `assets/pdf/YutaOshima_CV.pdf` にコピーします。2 ページに収まっていることを確認してください。
- 論文は種類ごとに、筆頭著者のものを先、共著を後に並べます。著者名は `Y. Oshima` の形で書きます。
- 学歴・職歴・受賞・査読はサイトの CV ページ(`assets/json/resume.json`)にもあります。CV のその部分を変えたら、こちらもそろえます。
- このリポジトリは公開です。PDF に出さない内容を、コメントアウトして `cv.tex` に残さないでください。

## 進め方

- `main` に直接コミットせず、ブランチを作ってプルリクエストにします。マージは本人が行います。
- コミットメッセージは英語、プルリクエストの説明は日本語で書きます。
