VI-iLOOP
[Vi-iLoop.exe 下載](https://drive.google.com/open?id=1Dp6L63pwxlJWfjUaYWqo7yO32Jsz2KUL&usp=drive_fs)

VI-LOOP
[Vi-Loop.exe 下載](https://drive.google.com/open?id=1DdGbirU-BIcKoTGOosEPJNw5quWMFGfw&usp=drive_fs)

本專案包含兩個小工具：

Vi-iLoop：圖片轉影片（Image to Video）  
支援 PNG 透明度處理，自動轉為 JPG 避免編碼問題  
支援圖片順序調整：上移 / 下移 / 反轉順序  
支援影片比例（16:9 / 9:16 / 1:1 / 4:3 / 21:9）  
支援畫面適配：黑邊鋪滿(不裁切) / 滿版裁切(無黑邊)  
支援精確總時長控制，自動循環圖片補滿時長  
可直接使用 python 執行，也可下載上方連結的 exe 檔案  
exe 檔案可能會有系統警告跳出  

Vi-Loop：影片循環補滿總時長（Video Loop）  
你設定總片長後，程式會計算原片需要循環幾次  
並用倍速微調（不裁減）讓總長度盡量貼近目標（可誤差幾秒到十幾秒）  

---

## 安裝說明

### Python 環境安裝

如果您想從原始碼執行，請先安裝 Python 3.8+ 然後安裝所需套件：

```bash
pip install -r requirements.txt
```

### 手動安裝套件

如果 requirements.txt 無法正常安裝，可以手動安裝：

```bash
pip install PySide6>=6.5.0
pip install Pillow>=10.0.0
pip install imageio-ffmpeg>=0.4.7
```

### 執行程式

安裝完成後，可以執行以下命令啟動程式：

```bash
python Vi-iLoop.py
```

**Vi-Loop（影片循環補滿）：**

```bash
python Vi-VLoop.py
```

### 注意事項

- 建議使用虛擬環境 (venv) 來避免套件衝突
- PNG 圖片會自動轉換為 JPG，透明背景會以底色合成後輸出
- 如果遇到 FFmpeg 相關錯誤，請確保系統已安裝相關編碼器
- 輸出影片使用H.264編碼，相容性佳
