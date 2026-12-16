# Vi-Loop ｜ 圖片轉影片與影片循環

![Vi-Loop 圖片轉影片與影片循環](docs/vi-banner.svg)

一組照片要輪播一分鐘，或想讓一支短片配合整段音樂的長度？先選手上的素材，再填入想要的總片長。

| 手上的素材 | Windows 下載 | 補滿時間的方式 |
| --- | --- | --- |
| 一張或多張圖片 | **[Vi-iLoop.exe ↗](https://drive.google.com/open?id=1Dp6L63pwxlJWfjUaYWqo7yO32Jsz2KUL&usp=drive_fs)** | 設定每張停留幾秒，依序循環。 |
| 一支影片 | **[Vi-Loop.exe ↗](https://drive.google.com/open?id=1DdGbirU-BIcKoTGOosEPJNw5quWMFGfw&usp=drive_fs)** | 保留完整片段，重複播放並微調倍速。 |

兩個 EXE 都放在 Google Drive，目前需要存取權。也可以使用 Python 執行。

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
> 若要精確控制片長，建議讓總秒數能被單張秒數整除。現有 Python 版會以完整的單張停留時間計算張數。

## Vi-Loop ｜ 影片循環補滿總時長

選一支影片、輸入目標秒數，按「輸出 Loop 影片」。程式會計算需要循環幾次，再微調播放速度，**不裁掉原片的開頭或結尾**。

例如 12 秒的片段要播滿一分鐘，重複 5 次即可。若目標長度無法整除，程式會調整倍速，讓總片長盡量接近設定值。依原版使用說明，實際誤差可能有幾秒到十幾秒。

<details>
<summary><strong>用 Python 執行 · 兩個工具的安裝與啟動</strong></summary>

原專案建議 Python 3.8 以上。請在專案資料夾內使用獨立虛擬環境。

```bash
python -m pip install -r requirements.txt
```

| 工具 | 啟動指令 |
| --- | --- |
| Vi-iLoop 圖片轉影片 | `python Vi-iLoop.py` |
| Vi-Loop 影片循環 | `python Vi-VLoop.py` |

若需手動安裝套件，請執行下列指令。

```bash
python -m pip install "PySide6>=6.5.0" "Pillow>=10.0.0" "imageio-ffmpeg>=0.4.7"
```

</details>

兩個工具都以 H.264 編碼輸出 MP4。若遇到 FFmpeg 錯誤，請檢查編碼器是否可用。Windows 開啟 EXE 時可能顯示安全提示，請先確認來源。

---

[**Tori Kira** · 作者與其他工具 ↗](https://link.jc-factory.net/)
