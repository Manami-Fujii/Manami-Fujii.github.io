# 本番サイトの更新ガイド

公開サイトは [manami-fujii.github.io](https://manami-fujii.github.io/) です。このガイドのファイルリンクは本番リポジトリを指します。

## どのファイルを編集するか

| 更新したい内容 | 編集するファイル | 編集の目印 |
| --- | --- | --- |
| Home の自己紹介 | [index.html](index.html) | `Home(About me)` の下の文章 |
| Education / Career | [career.md](career.md?plain=1) | 学歴や職歴の項目。日付と説明を該当する項目で更新 |
| Contact | [contact.md](contact.md?plain=1) | 連絡先の文章やリンク |
| Publication の論文 | [_data/published_papers.csv](_data/published_papers.csv) | 論文を1件につき1行で記録 |
| Publication の学会発表 | [_data/presentations.csv](_data/presentations.csv) | 学会発表を1件につき1行で記録 |
| Publication の見出しや表示形式 | [publication.md](publication.md?plain=1) | CSV の内容をページに並べるテンプレート |

本文の編集は GitHub で対象ファイルを開き、鉛筆のアイコンから行えます。変更内容を確認し、`Commit changes…` で保存します。作業用ブランチに保存した場合は、プルリクエストを `main` にマージすると公開に反映されます。

## Publication に新しい業績を追加する

通常は **「新規だけ追加」** を選びます。現在の掲載内容を残し、入力ファイルにある新規の公開業績だけを追加できます。

### 初回だけ

1. 本番リポジトリの GitHub ページで **Code → Download ZIP** を選び、ZIP をすべて展開します。更新作業のたびに最新の ZIP を使うか、手元のクローンを最新にしてください。
2. Windows に Python 3.10 以上を用意します。初めて Excel ファイルを使う場合は、PowerShell で次のコマンドを一度実行します。CSV だけを扱う場合、この追加インストールは不要です。

   ```powershell
   py -m pip install openpyxl
   ```

### 更新するたびに

1. 追加分の `.xlsx` または `.csv` を用意します。論文用と学会発表用は別々に処理します。researchmap の日本語の列名をそのまま使い、掲載する行の **公開の有無** は `disclosed` にします。新しい Excel 表を作る場合は、現在の CSV の見出し行をひな形にすると確実です。
2. 展開したフォルダのうち、`README_dev.md` があるフォルダをエクスプローラーで開きます。アドレスバーに `powershell` と入力して Enter を押し、次のコマンドを実行します。

   ```powershell
   py .\tools\update_publications.py
   ```

3. 論文なら `1`、学会発表なら `2` を入力します。次に入力ファイルのパスを入力します。エクスプローラーでファイルを右クリックして **パスのコピー** を選ぶと貼り付けられます。更新方法は原則 Enter で **新規だけ追加** を選びます。Excel に複数のシートがある場合は業績のシート名を入力します。
4. 画面に出る「追加」「更新」「出力合計」を確認します。出力先は入力ファイルと同じ場所に作られる `publication_upload` フォルダです。ファイル名は自動で決まります。
5. 本番 GitHub の [`_data` フォルダ](_data/) を開き、**Add file → Upload files** から、生成した CSV を同じファイル名でアップロードします。差分で既存の行が残っていることを確認して保存します。プルリクエストを使った場合は `main` にマージします。
6. [Actions の Pages ビルド](https://github.com/Manami-Fujii/Manami-Fujii.github.io/actions) が成功したら、[公開 Publication](https://manami-fujii.github.io/publication/) を再読み込みして、新しいタイトルが出ていることを確認します。

| 更新方法 | すでに掲載されている業績 | 新しい公開業績 |
| --- | --- | --- |
| 新規だけ追加（標準） | そのまま残す | 追加する |
| 追記と既存項目の更新 | 同じ業績の入力値がある列だけ更新する | 追加する |

同じ業績かどうかは、まず researchmap の ID で確認します。ID が一致しないときはタイトルと日付で確認します。タイトルや日付を訂正する場合は同じ ID を残してください。どちらの方法でも過去の掲載行は削除されません。非公開への切り替えや掲載取り下げが必要なときは、本番 CSV の該当行を直接確認して削除してください。

### 文字化けを防ぐ

変換ツールは UTF-8（BOM ありも可）と Windows の Shift_JIS 系（CP932）の CSV を読み込めます。researchmap の先頭に説明行がある場合も列名の行を探し、UTF-8（BOM なし）で書き出します。これは開発側の `convert.ipynb` で行っていた変換に相当します。Excel を入力にするときは `.xlsx` のまま選べます。公開に使うのは **変換後の CSV** です。
