**繁體中文（台灣）** · [English (US)](README.en-US.md) · [日本語](README.ja-JP.md)

# Vi-Loop｜JC.WAAKU

圖片轉影片與影片循環

啟動時會依系統的顯示語言選用繁體中文（台灣）、美式英文或日文，其他語言使用英文。

![Vi-Loop 圖片轉影片與影片循環](docs/vi-banner.svg)

選好圖片或短片，再填入總片長。圖片會依序輪播，影片則可依音樂長度調整播放速度和循環次數。

**[下載 Vi-Loop 原始碼](https://github.com/baphont/Vi-Loop/archive/refs/heads/main.zip)**　·　[作者與其他工具](https://link.jc-factory.net/)

| 手上的素材 | 啟動程式 | 補滿時間的方式 |
| --- | --- | --- |
| 一張或多張圖片 | Vi-iLoop.py | 依序輪播，最後一張只播放剩下的秒數。 |
| 一支影片 | Vi-VLoop.py | 選擇原速播完整圈，或微調倍速貼近目標。 |

> [!NOTE]
> **EXE 版首次執行會比較緩慢。** 第一次開啟或更新版本後首次啟動時，程式會將必要元件解壓到 `%LOCALAPPDATA%\JC.WORK\Runtime`。之後會直接使用本機已解壓的元件，不必每次重新解壓。
>
> Windows x64 單檔 EXE 可直接執行，無需另裝 Python 或 FreeCAD。從原始碼執行時，才需要依下方說明安裝 Python 和相依套件。

## 無標題列介面

拖曳頂端空白處移動視窗，雙擊可最大化或還原。右鍵開啟視窗選單，按右上角 × 關閉。左下角可切換配色。

| 深色 · 原配色 | 淺色 · 焙茶 |
| --- | --- |
| ![Vi-Loop dark](docs/preview-dark.png) | ![Vi-Loop light](docs/preview-light.png) |
| ![Vi-iLoop dark](docs/vi-iloop-dark.png) | ![Vi-iLoop light](docs/vi-iloop-light.png) |

## 從原始碼執行

解壓後在專案資料夾開啟 Windows PowerShell。使用 Python 3.11 建立獨立環境，只需設定一次。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

要輪播圖片，請執行 `.\.venv\Scripts\python.exe Vi-iLoop.py`。要循環影片，請執行 `.\.venv\Scripts\python.exe Vi-VLoop.py`。

## Vi-iLoop ｜ 圖片轉影片

**設定每張圖片的停留時間和影片總長度，讓程式自動重複輪播。** 例如 6 張商品照，每張顯示 5 秒，設定總長 60 秒，就會從頭到尾播兩輪。

- **順序**　可上移、下移，或一次反轉整組圖片的順序。
- **比例**　支援 16:9、9:16、1:1、4:3、21:9，也可以沿用原始比例。
- **透明 PNG**　先將透明區域與底色合成，再轉為 JPG 供影片編碼使用。

| 想保留什麼 | 畫面適配 |
| --- | --- |
| 包含邊緣的文字與完整構圖 | 選「黑邊鋪滿」，保留整張圖，空白處補黑邊。 |
| 讓畫面填滿螢幕 | 選「滿版裁切」，置中裁掉超出畫面的部分。 |

> [!TIP]
> 每張 5 秒、總長 12 秒，前三張會依序播放 5、5、2 秒。即使只要 2 秒，也能輸出第一張。影片採用 24 fps。

## Vi-Loop ｜ 影片循環補滿總時長

選一支影片、輸入目標秒數，按「輸出 Loop 影片」。程式會計算需要循環幾次，再微調播放速度，**不裁掉原片的開頭或結尾**。

例如原片 3 秒、目標 5 秒，選「貼近指定片長」會播兩圈、速度調至 1.2 倍。選「原速完整循環」則維持原速，輸出兩圈共 6 秒。製作音樂背景時請先確認想保留的是節奏還是片長。

## 輸出與限制

- 原速且格式相容時優先直接複製 H.264 畫面。有聲影片重複播放時會將音軌對齊後重新編成 AAC，減少接點累積誤差。
- 需要重新編碼時可選 CPU 或 NVIDIA。自動模式先實際試編，再決定是否使用 NVENC。可用 VI_FFMPEG 環境變數指定 FFmpeg 7.1 執行檔的完整路徑。
- 輸出為 MP4。請使用新檔名，工具會保留已存在的檔案。
- 建議使用短片與固定幀率素材。只處理第一組影音軌。變動幀率、HDR、長片及多聲道尚未完整測試。
- 測試使用合成素材，執行下列指令即可驗證輸出幀數與覆寫保護。

~~~powershell
.\.venv\Scripts\python.exe test_loop.py
~~~

---

[**Tori Kira** · 作者與其他工具 ↗](https://link.jc-factory.net/)

在 Windows x64 從原始碼打包，先安裝上述相依套件，再執行

```powershell
python -m pip install "pyinstaller>=6,<7" Pillow
python build.py
```
