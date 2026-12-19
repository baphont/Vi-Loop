# Vi-Loop／Vi-iLoop｜影片循環與圖片轉影片

Vi-Loop 會依指定片長自動計算影片的循環次數，可保留原速或調整播放速度。Vi-iLoop 會依照圖片順序和每張的停留時間，製作輪播影片。兩款都能輸出 MP4。

**繁體中文（台灣）** · [English (US)](README.en-US.md) · [日本語](README.ja-JP.md)

![Vi-Loop 圖片轉影片與影片循環](docs/vi-banner.svg)

## Windows x64 下載

v1.2.3　·　[Vi-Loop.exe](https://github.com/baphont/Vi-Loop/releases/download/v1.2.3/Vi-Loop.exe)　·　[Vi-iLoop.exe](https://github.com/baphont/Vi-Loop/releases/download/v1.2.3/Vi-iLoop.exe)

## Vi-Loop｜重播影片

1. 按「選擇影片」，輸入想要的總秒數。
2. 選「貼近指定片長」會調整播放速度。選「原速完整循環」會保留原速，播完最接近目標的整數圈，成品可能稍長或稍短。
3. 按「輸出 Loop 影片」，選擇新的 MP4 檔名。

## Vi-iLoop｜圖片輪播

1. 按「新增圖片」，排好順序。可上移、下移或反轉整組順序。
2. 設定每張圖片的停留秒數和影片總長。播完一輪後會從頭重播，最後一張只顯示剩下的時間。
3. 選「黑邊鋪滿」可保留整張圖。選「滿版裁切」會裁掉畫面邊緣。確認比例後按「輸出影片」。

支援原始比例、16:9、9:16、1:1、4:3 和 21:9。透明區域會填黑，輸出為 24 fps 的 MP4。

## 輸出與限制

請使用新檔名，程式會保留同名舊檔。影片只處理第一條影像和第一條音軌。建議用固定幀率短片，變動幀率、HDR、長片和多聲道仍未完整測試。

原速輸出時，程式會優先直接複製相容的 H.264 畫面。重播有聲影片時會對齊音軌並轉成 AAC。重新編碼可用 CPU 或 NVIDIA NVENC，自動模式會先試編。可用 `VI_FFMPEG` 指定 FFmpeg 7.1 路徑。

## 介面與預覽

介面會在啟動時跟隨 Windows 顯示語言。支援繁體中文、英文和日文，其他語言顯示英文。

拖曳視窗頂端的空白處可移動視窗，雙擊可放大或還原。按右鍵開啟視窗選單，按 × 關閉。左下角可切換深淺色。

| 深色 | 焙茶淺色 |
| --- | --- |
| ![Vi-Loop dark](docs/preview-dark.png) | ![Vi-Loop light](docs/preview-light.png) |
| ![Vi-iLoop dark](docs/vi-iloop-dark.png) | ![Vi-iLoop light](docs/vi-iloop-light.png) |

## Windows 執行檔與首次啟動

Windows x64 的單檔 EXE 可直接開啟，免裝 Python。首次啟動或更新後第一次開啟時，程式會把元件解壓到 `%LOCALAPPDATA%\JC.WORK\Runtime`，需要稍等。之後會沿用已解壓的元件。

## 介面字型

內建 [WAAKU Fold 方折體](fonts/README.md) SemiBold 600，免安裝，啟動時不需連網下載字型。字型採 [SIL OFL 1.1](fonts/OFL.txt) 授權，散布時請保留版權與授權文件。

## 下載與執行原始碼

[下載原始碼 ZIP](https://github.com/baphont/Vi-Loop/archive/refs/heads/main.zip)

ZIP 內是原始碼。解壓後在專案資料夾開啟 PowerShell，用 Python 3.11 安裝套件。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Vi-Loop · `.\.venv\Scripts\python.exe Vi-VLoop.py`

Vi-iLoop · `.\.venv\Scripts\python.exe Vi-iLoop.py`

測試幀數與覆寫保護 · `.\.venv\Scripts\python.exe test_loop.py`

## 自行打包 Windows x64 版

```powershell
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7" Pillow
.\.venv\Scripts\python.exe build.py
```

[Tori Kira · JC.WAAKU](https://link.jc-factory.net/)
