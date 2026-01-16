簡單的圖片轉影片工具，不需要另外下載影音剪輯軟體即可直接將圖片轉為MP4影片  
支援PNG透明度處理，自動轉換為JPG避免編碼問題  
支援圖片順序調整，可上移、下移、反轉順序  
可直接使用 python 執行，也可下載 [exe](https://drive.google.com/open?id=1l9uTzgEykMHod4tPlfc0TEix75UegmYQ&usp=drive_fs) 檔案  
exe 檔案可能會有系統警告跳出  

支援精確時長控制，設定720秒就輸出720秒，不會有時長誤差  
自動循環播放圖片達到設定時長，適合製作動態背景或展示影片  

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
pip install Pillow>=9.0.0
pip install imageio-ffmpeg>=0.4.7
```

### 執行程式

安裝完成後，可以執行以下命令啟動程式：

```bash
python Vi-I2V.py
```

### 注意事項

- 建議使用虛擬環境 (venv) 來避免套件衝突
- PNG圖片會自動轉換為JPG，透明背景會變為白色
- 如果遇到 FFmpeg 相關錯誤，請確保系統已安裝相關編碼器
- 輸出影片使用H.264編碼，相容性佳
