# WorldPack のティザー

アレックスの箱に 6 枚の記憶が収まる 14 秒のループです。サイト上では TMLR 2026 と CVPR 2026 WS の両方で同じ動画を使います。サイトのビルド時にこのフォルダのコードを実行する必要はありません。

## 村のデータから描き直す

Linux、Python 3.10 以降、C コンパイラ、FFmpeg と ffprobe、Node.js 18 以降を使用します。FFmpeg は libx264 と libwebp_anim が有効なものを使ってください。OpenMP があると描画を並列化できます。このディレクトリで次を実行します。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
sh render.sh
```

もとになる動画は `video/worldpack_alex_loop.mp4`（1920×1080、30 fps）です。`export.sh` がそこからサイト用のファイルを作り、`../../assets/img/publication_preview/` に置きます。再実行するとそれぞれを上書きします。

| ファイル                     | 大きさ               | 使う場所                   |
| ---------------------------- | -------------------- | -------------------------- |
| `worldpack_alex-300.mp4`     | 300×168、30 fps      | 文字の横（幅 150 px）      |
| `worldpack_alex-1280.mp4`    | 1280×720、30 fps     | スマートフォンの画面幅     |
| `worldpack_alex-1920.mp4`    | 1920×1080、30 fps    | 画像を押して拡大したとき   |
| `worldpack_alex-poster.webp` | 640×360              | 動画を読み込むまでの静止画 |
| `worldpack_alex.webp`        | 960×540、15 fps 相当 | 動画が自動で始まらない環境 |

動画と静止画は、ほかのティザーと共通の [`../preview_video.sh`](../preview_video.sh) で書き出します。ブラウザは動画を縮めるのが苦手で、1080p の動画を幅 150 px に置くと線がぎざぎざになるため、表示する場所に近い大きさを別々に用意しています。WebP は静止区間の重複フレームをまとめ、先頭と末尾を同じ絵にします。

- `data/world.npz` は LoopNav の `plains_village_20` をもとに復元した村です。`data/trajectory.npy` は歩行時の視点の軌跡です。ブロックの模様は `code/textures.py` で生成します。
- `code/s4.py` で視野の重なりと経過時間を評価し、`code/film.py` で記憶の厚みと動きを決めます。厚みの配分は 16、4、4、1、1、1 で、6 枚目で満杯になります。
- 水色の四角すいがこれから生成する視点、あとから 1 つずつ出る四角すいが記憶の視点です。2 つが重なる範囲は、その中の村だけを昼の明るさで描き、線で囲みます（`code/s4.py` の `Body` と `code/film4.c` の `Gem`）。
- 記憶の四角すいは白で出ます。白い枠が、これから生成する視点の手前から奥へ重なりをなぞり、通ったところが昼の明るさに変わります。なぞり終えると記憶の色がつきます。なぞる時間は `code/film.py` の `SCAN` と `DONE`（1 枚分の時間に対する割合）、枠の形は `Body.cut` で決めています。村に立つ小さい四角すいは各視点のカメラで、同じときに同じ色がつき、写真が箱へ飛んだあとも残ります。
- 線の太さは `code/film.py` の `W_VIEW`（水色）、`W_MEM`（記憶）、`W_LAP`（重なり）、`W_SCAN`（重なりをなぞる枠）、`W_CAM`（小さい四角すい）、`W_PATH`（経路）で決めています。単位は 1080p での画素数です。サイト上の幅 150 px の表示でも形がわかるように太くし、重なりの線だけは水色の線を隠さないように細くしています。四角すいの線は、地形の向こうに隠れる部分も同じ濃さで描きます（`HID`）。小さい四角すいの大きさは `PT` で変わります。
- `head/` の各 JSON に、正面、上縁、側面の配色を保存しています。`code/plates.py` で影のない地面を描き、`code/loop.py` の `visibility` でカメラの動きに合わせて箱と影を出し入れします。
- `code/verify_loop.py` は 420 フレームの時刻、元映像との位置合わせ、最初と最後のフレームの一致を検査します。

元動画の入力は不要です。照明と各視点の画像は初回に生成します。村や視点を変更して描き直す場合は、生成済みの `data/light.npz` と `data/photos.npz` を削除してから実行してください。描画環境やエンコーダーのバージョンにより、画素値やファイルサイズは多少変わります。

## 箱のキャラクターを選ぶ

引数なしの `sh render.sh` と `sh render.sh alex` は、従来どおりサイト用のアレックス版を更新します。ほかの 3 体は次のコマンドで個別に描画できます。

```sh
sh render.sh steve
sh render.sh creeper
sh render.sh enderman
```

この 3 体のファイルはキャラクター別の名前で `video/` に保存され、サイト用のファイルは変わりません。例えばスティーブ版は `video/worldpack_steve_loop.mp4`、`video/worldpack_steve-300.mp4`、`video/worldpack_steve.webp` などです。

## 手元の完成動画からサイト用のファイルだけを作る

14 秒、30 fps の完成動画がある場合は、次のコマンドでサイト用のファイルだけを更新できます。

```sh
sh export.sh /path/to/worldpack_alex_loop.mp4
```
