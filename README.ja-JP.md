# Vi-Loop／Vi-iLoop｜動画のループと画像の動画化

Vi-Loop は指定した長さに合わせて動画の繰り返し回数を計算します。元の速度を保つことも、再生速度を調整することもできます。Vi-iLoop は画像の順番と 1 枚あたりの表示時間に合わせてスライドショーを作ります。どちらも MP4 で保存できます。

[繁體中文（台灣）](README.md) · [English (US)](README.en-US.md) · **日本語**

![Vi-Loop](docs/vi-banner.svg)

## Windows x64 版のダウンロード

v1.2.3　·　[Vi-Loop.exe](https://github.com/baphont/Vi-Loop/releases/download/v1.2.3/Vi-Loop.exe)　·　[Vi-iLoop.exe](https://github.com/baphont/Vi-Loop/releases/download/v1.2.3/Vi-iLoop.exe)

## Vi-Loop｜動画を繰り返す

1. 「動画を選択」を押し、仕上がりの長さを秒数で指定します。
2. 「速度を微調整して指定時間に合わせる」を選ぶと再生速度が変わります。「元の速度で最も近い周回数にする」では最後まで再生するため、指定より長くなったり短くなったりします。
3. 「ループ動画を書き出す」を押し、新しい MP4 ファイル名を指定します。

## Vi-iLoop｜画像をスライドショーにする

1. 「画像を追加」を押して順番を決めます。1 枚ずつ上下に移動したり、全体を逆順にしたりできます。
2. 1 枚あたりの表示時間と全体の長さを指定します。一巡すると先頭に戻り、最後の画像は残り時間だけ表示されます。
3. 端まで残すには「全体を表示（黒帯あり）」、端を切り取って画面を埋めるには「画面いっぱいに切り抜く」を選びます。縦横比を確認し、「動画を書き出す」を押します。

元の縦横比のほか、16:9、9:16、1:1、4:3、21:9 に対応しています。透明部分は黒になり、24 fps の MP4 で保存されます。

## 書き出し時の注意

既存ファイルは上書きしません。新しい名前を指定してください。Vi-Loop は最初の映像・音声トラックを使います。固定フレームレートの短い動画を推奨します。可変フレームレート、HDR、長尺動画、多チャンネル音声の検証は限定的です。

等速では対応する H.264 映像を優先してそのままコピーします。音声は繰り返し位置を合わせて AAC に変換します。再エンコードには CPU または NVIDIA NVENC を使えます。自動選択では事前に動作を確認します。`VI_FFMPEG` で FFmpeg 7.1 のパスを指定できます。

## 画面と操作

起動時に Windows の表示言語に合わせて、日本語、繁体字中国語、英語のいずれかで表示します。その他の言語では英語になります。

上部の余白をドラッグすると移動、ダブルクリックすると最大化・元に戻す操作ができます。右クリックでメニューを開き、× で閉じます。左下で配色を切り替えられます。

| ダーク | ライト・ほうじ茶 |
| --- | --- |
| ![Vi-Loop dark](docs/ja-JP/preview-dark.png) | ![Vi-Loop light](docs/ja-JP/preview-light.png) |
| ![Vi-iLoop dark](docs/ja-JP/vi-iloop-dark.png) | ![Vi-iLoop light](docs/ja-JP/vi-iloop-light.png) |

## Windows 版の初回起動

Windows x64 版の EXE は Python をインストールせずに実行できます。初回と更新後の初回は `%LOCALAPPDATA%\JC.WORK\Runtime` に必要なファイルを展開するため、起動に少し時間がかかります。次回からは展開済みのファイルを使います。

## 画面のフォント

[WAAKU Fold](fonts/README.md) SemiBold 600 を同梱しています。フォントのインストールや起動時のダウンロードは不要です。フォントを再配布する際は著作権表示と [SIL OFL 1.1](fonts/OFL.txt) のライセンス文書を同梱してください。

## ソースコードから起動する

[ソースコードをダウンロード（ZIP）](https://github.com/baphont/Vi-Loop/archive/refs/heads/main.zip)

ZIP にはソースコードが入っています。展開したフォルダーで PowerShell を開き、Python 3.11 で必要なパッケージをインストールします。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Vi-Loop · `.\.venv\Scripts\python.exe Vi-VLoop.py`

Vi-iLoop · `.\.venv\Scripts\python.exe Vi-iLoop.py`

フレーム数と上書き防止のテスト · `.\.venv\Scripts\python.exe test_loop.py`

## Windows x64 版のビルド

```powershell
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7" Pillow
.\.venv\Scripts\python.exe build.py
```

[Tori Kira · JC.WAAKU](https://link.jc-factory.net/)
