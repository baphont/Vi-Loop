"""UI language only. Keep file paths, media and saved preferences independent."""
import os as _os
import sys as _sys

def _language():
    tag = _os.environ.get("JC_UI_LANG", "").strip()
    if not tag and _sys.platform == "win32":
        try:
            import ctypes
            # The Windows display language can differ from date/number formats.
            code = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff
            if code:
                return {4: "zh-TW", 17: "ja-JP"}.get(code, "en-US")
        except (AttributeError, OSError):
            pass
    if not tag:
        try:
            from PySide6.QtCore import QLocale
            tag = next(iter(QLocale.system().uiLanguages()), "")
        except ImportError:
            tag = _os.environ.get("LANG", "")
    return {"zh": "zh-TW", "ja": "ja-JP"}.get(tag.lower().replace("_","-").split("-")[0], "en-US")

LANG = _language()

def tr(zh, en, ja):
    return zh if LANG == "zh-TW" else ja if LANG == "ja-JP" else en

def msg(text):
    if LANG == "zh-TW":
        return text
    return MESSAGES[text][LANG == "ja-JP"]


MESSAGES = {
    ' 秒': (' sec', ' 秒'),
    ' ＋ 最後一張 {} 秒': (' + last slide {} s', ' ＋ 最後の画像 {} 秒'),
    '16:9 (YouTube標準)': ('16:9 (YouTube)', '16:9（YouTube 標準）'),
    '1:1 (方形)': ('1:1 (Square)', '1:1（正方形）'),
    '21:9 (電影)': ('21:9 (Cinema)', '21:9（シネマ）'),
    '4:3 (傳統)': ('4:3 (Standard)', '4:3（標準）'),
    'H.264 搭配 AAC 或無聲時，原速優先複製畫面。': ('At normal speed, copy H.264 video when audio is AAC or absent.', '等速で音声が AAC または無音なら H.264 映像をそのままコピーします。'),
    'MP4檔案 (*.mp4);;所有檔案 (*.*)': ('MP4 files (*.mp4);;All files (*.*)', 'MP4 ファイル (*.mp4);;すべてのファイル (*.*)'),
    'Vi-Loop\u3000影片循環': ('Vi-Loop · Video loop', 'Vi-Loop\u3000動画ループ'),
    'Vi-iLoop\u3000圖片輪播': ('Vi-iLoop · Slideshow', 'Vi-iLoop\u3000スライドショー'),
    '{} 段 × {} 秒': ('{} slides × {} s', '{} 枚 × {} 秒'),
    '{}\u3000｜\u3000共 {} 秒 · {} 幀': ('{} · {} s · {} frames', '{}\u3000合計 {} 秒 · {} フレーム'),
    '⚙️ 設置': ('⚙️ Settings', '⚙️ 設定'),
    '⬆️ 上移': ('⬆️ Move up', '⬆️ 上へ'),
    '⬇️ 下移': ('⬇️ Move down', '⬇️ 下へ'),
    '優先直拷': ('Prefer stream copy', 'コピーを優先'),
    '儲存影片': ('Save video', '動画を保存'),
    '原始比例': ('Original ratio', '元の比率'),
    '原片 {} 秒   ×   {} 圈    ｜    {} 倍速    ｜    預計 {} 秒   ·   {}': ('Source {} s × {} loops · {}× · Est. {} s · {}', '元動画 {} 秒 × {} 周 · {} 倍速 · 約 {} 秒 · {}'),
    '原速完整循環 · 取最接近的整圈': ('Whole loops at original speed', '元の速度で最も近い周回数にする'),
    '原速直拷 · 影音未重編': ('Stream copy · No re-encoding', '等速コピー · 再エンコードなし'),
    '同名檔案已存在': ('File already exists', '同名のファイルがあります'),
    '圖片檔案 (*.jpg *.jpeg *.png *.bmp *.gif);;所有檔案 (*.*)': ('Images (*.jpg *.jpeg *.png *.bmp *.gif);;All files (*.*)', '画像 (*.jpg *.jpeg *.png *.bmp *.gif);;すべてのファイル (*.*)'),
    '尚未選擇影片': ('No video selected', '動画が選択されていません'),
    '已上移圖片': ('Moved up', '上に移動しました'),
    '已下移圖片': ('Moved down', '下に移動しました'),
    '已反轉圖片順序': ('Order reversed', '順序を反転しました'),
    '已完成 · {}': ('Done · {}', '完了 · {}'),
    '已新增 {} 張圖片': ('Images added: {}', '画像を {} 枚追加しました'),
    '已清空所有圖片': ('Cleared all images', 'すべての画像を削除しました'),
    '已移除圖片': ('Image removed', '画像を削除しました'),
    '已輸出影片 · ': ('Exported · ', '書き出し完了 · '),
    '已選擇影片': ('Video selected', '動画を選択しました'),
    '影像直拷 · 音軌重新對齊': ('Video copied · Audio resynced', '映像コピー · 音声再同期'),
    '影片比例:': ('Aspect ratio:', 'アスペクト比：'),
    '影片編碼失敗': ('Video encoding failed', '動画のエンコードに失敗しました'),
    '影片總時長:': ('Total duration:', '動画の長さ：'),
    '影片製作失敗: {}': ('Could not create the video: {}', '動画を作成できませんでした：{}'),
    '影片製作完成！': ('Video created.', '動画を作成しました。'),
    '成功': ('Done', '完了'),
    '找不到 FFmpeg，請將 VI_FFMPEG 設為執行檔的完整路徑。': ('FFmpeg not found. Set VI_FFMPEG to its full path.', 'FFmpeg が見つかりません。VI_FFMPEG に実行ファイルのフルパスを設定してください。'),
    '未產生有效成品': ('No valid output file was created.', '有効なファイルが出力されませんでした。'),
    '正在製作影片…': ('Creating video…', '動画を作成中…'),
    '每張圖片時長:': ('Time per image:', '画像ごとの時間：'),
    '準備就緒': ('Ready', '準備完了'),
    '滿版裁切': ('Crop to fill', '画面いっぱいに切り抜く'),
    '滿版裁切 (無黑邊)': ('Crop to fill', '画面いっぱいに切り抜く'),
    '為保護原檔，請改用未使用的檔名。': ('Choose an unused filename to protect the original.', '元ファイルを保護するため、別のファイル名を指定してください。'),
    '無效片長': ('Invalid duration', '長さが無効です'),
    '無法讀取影片幀率': ('Could not read the frame rate.', 'フレームレートを取得できません。'),
    '無法輸出': ('Cannot export', '書き出せません'),
    '無法辨識影片或片長': ('Could not identify the video or its duration.', '動画または長さを認識できません。'),
    '畫面直拷 · 音軌對齊': ('Copy video · Sync audio', '映像コピー · 音声同期'),
    '畫面適配:': ('Image fit:', '画像の配置：'),
    '自動 · 優先 NVIDIA，失敗改 CPU': ('Auto · NVIDIA, then CPU', '自動 · NVIDIA 優先、失敗時 CPU'),
    '自動會先試編 3 幀。選擇 NVIDIA 時若無法使用，將直接回報原因。': ('Auto tests three frames. NVIDIA mode reports errors without switching to CPU.', '自動では 3 フレームを試します。NVIDIA 指定時は失敗の原因を表示します。'),
    '處理中…': ('Processing…', '処理中…'),
    '請先選擇圖片檔案': ('Select images first.', '先に画像を選択してください。'),
    '請先選擇影片': ('Choose a video first.', '先に動画を選択してください。'),
    '請加入圖片並設定正秒數': ('Add images and enter a duration above zero.', '画像を追加し、0 より長い時間を指定してください。'),
    '請指定正秒數': ('Enter a duration above zero.', '0 より長い時間を指定してください。'),
    '請重新選擇影片': ('Select the video again.', '動画を選び直してください。'),
    '貼近指定片長 · 微調倍速': ('Adjust speed to match duration', '速度を微調整して指定時間に合わせる'),
    '輸出失敗': ('Export failed', '書き出し失敗'),
    '輸出完成！\n{}': ('Exported!\n{}', '書き出しました。\n{}'),
    '輸出總時長:': ('Output duration:', '出力時間：'),
    '選擇圖片檔案': ('Choose images', '画像を選択'),
    '選擇影片': ('Choose video', '動画を選択'),
    '重新編碼': ('Re-encode', '再エンコード'),
    '錯誤': ('Error', 'エラー'),
    '黑邊鋪滿 (不裁切)': ('Fit with black bars', '全体を表示（黒帯あり）'),
    '🎛️ 操作': ('🎛️ Actions', '🎛️ 操作'),
    '💾 輸出 Loop 影片': ('💾 Export loop', '💾 ループ動画を書き出す'),
    '💾 輸出影片': ('💾 Export video', '💾 動画を書き出す'),
    '📁 圖片檔案': ('📁 Images', '📁 画像'),
    '📁 新增圖片': ('📁 Add images', '📁 画像を追加'),
    '📁 選擇影片': ('📁 Choose video', '📁 動画を選択'),
    '📊 轉檔進度': ('📊 Export progress', '📊 書き出し状況'),
    '📼 輸入影片': ('📼 Input video', '📼 入力動画'),
    '🔄 反轉順序': ('🔄 Reverse order', '🔄 逆順にする'),
    '🔄 清空': ('🔄 Clear', '🔄 すべて削除'),
    '🗑️ 移除': ('🗑️ Remove', '🗑️ 削除'),
}
