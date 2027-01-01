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
- ティザー画像は `assets/img/publication_preview/` に置き、`python3 _teasers/previews.py 画像のパス` でサイト用の軽いファイルにしてから、`preview={名前.webp}` で指定します。PNG や JPG は、同じ大きさの WebP になります。PNG や GIF をそのまま指定すると、ページが重くなります(2026 年 12 月に、トップページの読み込みを PC で 25 MB から 5 MB ほどに減らしました)。
- 動くティザー(GIF、アニメーション WebP)は、本体のほかに `_small.webp`(幅 480 px)と `_still.webp`(1 コマ目)ができます。`_small.webp` があるものを、サイトは動くティザーとして扱います(`_includes/moving_preview.liquid`)。最初は 1 コマ目を表示し、画面に近づいてから動画を読み込みます(`assets/js/moving-previews.js`)。画像と文字が横に並ぶ画面では `_small.webp` を、スマホと拡大表示では本体を使います。本体を差し替えたら、同じコマンドで残りの 2 つも作り直してください。
- 映像から作る動くティザーは、GIF ではなくアニメーション WebP にします(色数の制限がなく、同じ容量で大きくできます)。スマホ幅や拡大表示でも粗く見えないように、幅は 960 px ほどにします。Eclipse Tokyo のティザーは、ゲームのリポジトリ(`shim0114/eclipse-tokyo`)の `docs/media/eclipse-tokyo-astra-main-1080p.mp4` の冒頭 12 秒から作りました(960 px、15 fps、品質 66)。
- WorldPack のティザーは `_teasers/worldpack/` のコードで描いています。見せ方は本人が選んだもので、視点が重なる部分は村だけが昼の明るさになる演出、箱はアレックスです。線の太さも本人が選びました。最初の版と比べて、大きい四角すいは 4 倍、村に立つ小さい四角すいは 4 倍(大きさは 1.1 倍)、経路は 3 倍で、重なりを囲む線だけは最初の版の細さのままです。カメラが遠い最初と最後の場面では、小さい四角すいどうしが重なりすぎないように、少し小さくしています(`code/film.py` の `FAR`)。四角すいの線は、地形に隠れる部分を薄くします(薄くしない案も試して、薄いほうに戻しました)。記憶の四角すいは白で出て、重なりをスキャンし終えると色がつきます。色は信号と同じで、多く残す記憶が緑、中くらいが黄、少しだけ残す記憶が赤です(濃淡・1 色・信号・ヒートマップの 4 案から本人が選びました)。スキャンのときに重なりをなぞる枠も、重なりを囲む線と同じ細さにします。1080p の動画にする案も試しましたが、本人の希望で今の形式(アニメーション WebP)のままにしています。
- 論文リストの画像の幅は、画像と文字が横に並ぶ画面で 150 px、PC では文字の右に 50 px の余白を残します(本人の希望)。`_sass/_base.scss` の `.publications` で指定しています。
- NeurIPS や ICLR のように OpenReview で公開されている論文は、`url` に OpenReview のフォーラムのリンクを入れます。
- ダウンロード数のバッジ(`impact_badge={160K+ downloads on Hugging Face}`)の数字は、サイトをビルドするたびに `huggingface` のリンク先の累計ダウンロード数に置き換わります(`_plugins/huggingface-downloads.rb`)。上から 2 桁だけ残して切り捨てます(168,231 なら 160K+)。bib に書いた数字は、取得に失敗したときに出る予備です。バッジのリンク先は `impact_url` で、本人がダウンロード数を見ている Model Pulse のページにしています。

### サイドプロジェクト

- ゲームは `_data/side_projects.yml` に書きます。新しいゲームは `projects` のいちばん上に足してください。サイドプロジェクトのページは、論文の一覧と同じ形で、種類の名前(Vibe-coded games)を見出しにして並べます。
- トップページの side projects は、ゲーム全部で 1 件です。いちばん上のゲームの動画を自動で出すので、常に最新のゲームの動画が載ります(本人の希望)。ゲーム名と年の並びも、同じファイルから出ます。
- 動画は `assets/img/publication_preview/` に `NAME.webp` を置き、`python3 _teasers/previews.py` で `NAME_small.webp` と `NAME_still.webp` を作ります。`teaser:` には、拡張子なしの `NAME` を書きます。
- サイドプロジェクトのページでは、動画を論文の画像より大きく見せます(`_sass/_base.scss` の `.side-projects`)。
- KAGESUMI のティザーは、ゲームの見せ場集の動画(1080p)から 10 秒ぶんを選んで作りました(960 px、15 fps、品質 44)。

### About ページ

- 研究紹介の段落(`_pages/about.md` の `research-themes`)は文章だけにします。会議名のリンクや、カーソルを合わせたときの表示は付けません(本人の希望)。
- 段落の中の研究テーマは `<strong>` で囲みます。下線のマーカーは `_sass/_research_threads.scss` で付けています。
- selected に入れる論文と並び順は本人が決めます。いまは AutoRef、MultiBanana、WorldPack、DLBS、SSM(ICLR 2024 WS)の順で、WACV 2027 は入れていません。並びは `papers.bib` に書いた順です。
- 一段落目のインターン先は、CV(`_cv/cv.tex` と `assets/json/resume.json`)の職歴とそろえます。

### CV

- `_cv/` で `make`(中身は `latexmk -pdf cv.tex`)を実行すると `cv.pdf` ができます。これを `assets/pdf/YutaOshima_CV.pdf` にコピーします。2 ページに収まっていることを確認してください。
- 論文は種類ごとに、筆頭著者のものを先、共著を後に並べます。著者名は `Y. Oshima` の形で書きます。
- 学歴・職歴・受賞・査読はサイトの CV ページ(`assets/json/resume.json`)にもあります。CV のその部分を変えたら、こちらもそろえます。
- このリポジトリは公開です。PDF に出さない内容を、コメントアウトして `cv.tex` に残さないでください。

## 進め方

- `main` に直接コミットせず、ブランチを作ってプルリクエストにします。マージは本人が行います。
- コミットメッセージは英語、プルリクエストの説明は日本語で書きます。
