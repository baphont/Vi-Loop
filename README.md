# Vi-Loop ｜ 圖片輪播與影片循環

想做一分鐘的展示影片，先看手上是幾張照片，還是一支短片。

| 素材 | 工具與用途 | Windows 下載 |
| --- | --- | --- |
| 多張圖片 | Vi-iLoop 把圖片依序排成 MP4 | [Vi-iLoop.exe](https://drive.google.com/open?id=1Dp6L63pwxlJWfjUaYWqo7yO32Jsz2KUL&usp=drive_fs) |
| 一支短片 | Vi-Loop 重複播放並微調速度，讓片長接近目標 | [Vi-Loop.exe](https://drive.google.com/open?id=1DdGbirU-BIcKoTGOosEPJNw5quWMFGfw&usp=drive_fs) |

Google Drive 連結需要存取權。

 [作者與其他工具](https://linktr.ee/tori.kira)

## 圖片輪播

加入圖片後用「上移」、「下移」或「反轉順序」安排播放次序。直式短片選 9:16，橫式影片選 16:9。保留完整構圖可選黑邊，想填滿畫面可選置中裁切。透明 PNG 會先合成底色。

**範例**　6 張商品照，每張 5 秒，總片長填 60 秒，就能播完兩輪。現行版本只計算完整的圖片停留時間，建議讓總秒數可以被單張秒數整除。

## 影片循環

選一支短片，輸入總秒數，按「輸出 Loop 影片」。例如 12 秒的影片要做成一分鐘，剛好可以播 5 次。無法整除時，工具會選擇循環次數，再調整影片和原有音軌的速度。輸出後請試聽接點並核對時長。

## 從原始碼啟動

```sh
python -m pip install -r requirements.txt
```

圖片輪播執行 `python Vi-iLoop.py`。影片循環執行 `python Vi-VLoop.py`。兩個工具都使用 FFmpeg 輸出 H.264 MP4。
