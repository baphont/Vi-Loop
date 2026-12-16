import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QFrame,
    QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QFileDialog, QSpinBox, QMessageBox, QProgressBar, QStyle, QComboBox
)
from PySide6.QtGui import QFont, QIcon
from PySide6.QtCore import Qt, Signal, QObject
import threading
import subprocess
import tempfile
import shutil
import imageio_ffmpeg
from PIL import Image

class WorkerSignals(QObject):
    """工作線程信號"""
    finished = Signal()
    error = Signal(str)
    status = Signal(str)

class SimpleVideoCreator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setFixedSize(900, 700)
        self.setWindowTitle("Vi-iLoop 1.0")
        from pathlib import Path
        from PySide6.QtGui import QIcon as BrandIcon
        self.setWindowIcon(BrandIcon(str(Path(__file__).resolve().parent / "docs" / "jc-display.png")))
        self.image_files = []
        self.signals = WorkerSignals()
        
        self.setup_ui()
        self.setup_dark_theme()
        self.setup_signals()
    
    def setup_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background-color: #000000; color: #FFFFFF; }
            QLabel { color: #FFFFFF; }
            QPushButton { 
                background-color: #333333; color: #FFFFFF; 
                border: 1px solid #555555; padding: 6px 8px; 
                border-radius: 4px; font-size: 11px;
                min-height: 30px;
                max-height: 30px;
            }
            QPushButton:hover { background-color: #444444; }
            QListWidget { 
                background-color: #1a1a1a; color: #FFFFFF; 
                border: 1px solid #333333; 
            }
            QSpinBox { 
                background-color: #333333; color: #FFFFFF; 
                border: 1px solid #555555; padding: 5px; 
            }
            QProgressBar { 
                background-color: #333333; border: 1px solid #555555; 
                border-radius: 4px; text-align: center; color: #FFFFFF; 
            }
            QProgressBar::chunk { background-color: #4CAF50; border-radius: 4px; }
        """)
    
    def setup_signals(self):
        """設置信號連接"""
        self.signals.finished.connect(self.on_finished)
        self.signals.error.connect(self.on_error)
        self.signals.status.connect(self.on_status)
    
    def on_finished(self):
        """完成處理"""
        self.progress_bar.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.information(self, "成功", "影片製作完成！")
    
    def on_error(self, error_msg):
        """錯誤處理"""
        self.progress_bar.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.critical(self, "錯誤", f"影片製作失敗: {error_msg}")
    
    def on_status(self, status_msg):
        """狀態更新"""
        self.status_label.setText(status_msg)
    
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 網址
        url_layout = QHBoxLayout()
        url_layout.addStretch()
        
        url_label = QLabel()
        url_label.setTextFormat(Qt.TextFormat.RichText)
        url_label.setOpenExternalLinks(True)
        url_label.setText('<a href="https://link.jc-factory.net/" style="color: #4CAF50; text-decoration: none; font-weight:bold;">https://link.jc-factory.net/</a>')
        url_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        url_layout.addWidget(url_label)
        
        layout.addLayout(url_layout)
        
        # 圖片列表和按鈕的水平佈局
        list_button_layout = QHBoxLayout()
        
        # 圖片列表
        list_frame = QFrame()
        list_layout = QVBoxLayout(list_frame)
        
        list_title = QLabel("📁 圖片檔案")
        list_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        list_layout.addWidget(list_title)
        
        self.image_listbox = QListWidget()
        self.image_listbox.setMinimumHeight(200)
        self.image_listbox.setMaximumWidth(400)  # 限制寬度
        self.image_listbox.setMaximumHeight(300)  # 設置最大高度
        list_layout.addWidget(self.image_listbox)
        
        list_button_layout.addWidget(list_frame)
        
        # 按鈕區域
        button_frame = QFrame()
        button_layout = QVBoxLayout(button_frame)
        
        button_title = QLabel("🎛️ 操作")
        button_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        button_layout.addWidget(button_title)
        
        add_btn = QPushButton("📁 新增圖片")
        add_btn.clicked.connect(self.add_images)
        button_layout.addWidget(add_btn)
        
        up_btn = QPushButton("⬆️ 上移")
        up_btn.clicked.connect(self.move_image_up)
        button_layout.addWidget(up_btn)
        
        down_btn = QPushButton("⬇️ 下移")
        down_btn.clicked.connect(self.move_image_down)
        button_layout.addWidget(down_btn)
        
        reverse_btn = QPushButton("🔄 反轉順序")
        reverse_btn.clicked.connect(self.reverse_order)
        button_layout.addWidget(reverse_btn)
        
        remove_btn = QPushButton("🗑️ 移除")
        remove_btn.clicked.connect(self.remove_selected_image)
        button_layout.addWidget(remove_btn)
        
        clear_btn = QPushButton("🔄 清空")
        clear_btn.clicked.connect(self.clear_images)
        button_layout.addWidget(clear_btn)
        
        button_layout.addStretch()
        list_button_layout.addWidget(button_frame)
        
        layout.addLayout(list_button_layout)
        
        # 設置
        settings_frame = QFrame()
        settings_layout = QVBoxLayout(settings_frame)
        
        settings_title = QLabel("⚙️ 設置")
        settings_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        settings_layout.addWidget(settings_title)
        
        # 影片比例
        ratio_layout = QHBoxLayout()
        ratio_layout.addWidget(QLabel("影片比例:"))
        self.ratio_combo = QComboBox()
        self.ratio_combo.addItems([
            "16:9 (YouTube標準)",
            "9:16 (Shorts/Reels)", 
            "1:1 (方形)",
            "4:3 (傳統)",
            "21:9 (電影)",
            "原始比例"
        ])
        self.ratio_combo.setCurrentText("16:9 (YouTube標準)")
        ratio_layout.addWidget(self.ratio_combo)
        ratio_layout.addStretch()
        settings_layout.addLayout(ratio_layout)
        
        # 畫面適配
        fit_layout = QHBoxLayout()
        fit_layout.addWidget(QLabel("畫面適配:"))
        self.fit_combo = QComboBox()
        self.fit_combo.addItems([
            "黑邊鋪滿 (不裁切)",
            "滿版裁切 (無黑邊)"
        ])
        self.fit_combo.setCurrentText("黑邊鋪滿 (不裁切)")
        fit_layout.addWidget(self.fit_combo)
        fit_layout.addStretch()
        settings_layout.addLayout(fit_layout)
        
        # 每張圖片時長
        duration_layout = QHBoxLayout()
        duration_layout.addWidget(QLabel("每張圖片時長:"))
        self.duration_spinbox = QSpinBox()
        self.duration_spinbox.setRange(1, 60)
        self.duration_spinbox.setValue(5)
        self.duration_spinbox.setSuffix(" 秒")
        duration_layout.addWidget(self.duration_spinbox)
        duration_layout.addStretch()
        settings_layout.addLayout(duration_layout)
        
        # 總時長
        total_layout = QHBoxLayout()
        total_layout.addWidget(QLabel("影片總時長:"))
        self.total_duration_spinbox = QSpinBox()
        self.total_duration_spinbox.setRange(1, 3600)
        self.total_duration_spinbox.setValue(35)
        self.total_duration_spinbox.setSuffix(" 秒")
        total_layout.addWidget(self.total_duration_spinbox)
        total_layout.addStretch()
        settings_layout.addLayout(total_layout)
        
        layout.addWidget(settings_frame)
        
        # 進度條
        progress_frame = QFrame()
        progress_layout = QVBoxLayout(progress_frame)
        
        progress_title = QLabel("📊 轉檔進度")
        progress_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        progress_layout.addWidget(progress_title)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)
        
        layout.addWidget(progress_frame)
        
        # 輸出按鈕
        self.export_btn = QPushButton("💾 輸出影片")
        self.export_btn.clicked.connect(self.export_video)
        self.export_btn.setMinimumHeight(50)
        layout.addWidget(self.export_btn)
        
        # 狀態
        self.status_label = QLabel("準備就緒")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-size: 12px;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
    
    def adjust_image_aspect_ratio(self, image_path, target_size, fit_mode="contain"):
        """固定輸出 target_size。

        fit_mode:
            - contain: 等比縮放放進畫布，黑邊補滿(不裁切)
            - cover: 等比縮放撐滿畫布，超出部分置中裁切(無黑邊)
        """
        try:
            target_width, target_height = target_size

            img = Image.open(image_path)
            if img.mode == 'P':
                img = img.convert('RGBA')

            src_width, src_height = img.size
            if src_width <= 0 or src_height <= 0:
                return None

            if fit_mode == "cover":
                scale = max(target_width / src_width, target_height / src_height)
            else:
                scale = min(target_width / src_width, target_height / src_height)

            new_width = max(1, int(round(src_width * scale)))
            new_height = max(1, int(round(src_height * scale)))
            resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            if fit_mode == "cover":
                left = max(0, (new_width - target_width) // 2)
                top = max(0, (new_height - target_height) // 2)
                right = left + target_width
                bottom = top + target_height
                cropped = resized.crop((left, top, right, bottom))
                if cropped.mode == 'RGBA':
                    canvas = Image.new('RGB', (target_width, target_height), (0, 0, 0))
                    canvas.paste(cropped, (0, 0), cropped.split()[-1])
                    return canvas
                return cropped.convert('RGB')

            canvas = Image.new('RGB', (target_width, target_height), (0, 0, 0))
            x = (target_width - new_width) // 2
            y = (target_height - new_height) // 2
            if resized.mode == 'RGBA':
                canvas.paste(resized, (x, y), resized.split()[-1])
            else:
                canvas.paste(resized.convert('RGB'), (x, y))
            return canvas
        except Exception as e:
            print(f"調整比例失敗 {os.path.basename(image_path)}: {e}")
            return None

    def add_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "選擇圖片檔案", "", 
            "圖片檔案 (*.jpg *.jpeg *.png *.bmp *.gif);;所有檔案 (*.*)"
        )
        
        if files:
            for file in files:
                abs_path = os.path.abspath(file)
                if abs_path not in self.image_files:
                    self.image_files.append(abs_path)
                    self.image_listbox.addItem(os.path.basename(file))
            
            self.status_label.setText(f"已新增 {len(files)} 張圖片")
    
    def remove_selected_image(self):
        current_row = self.image_listbox.currentRow()
        if current_row >= 0:
            self.image_listbox.takeItem(current_row)
            del self.image_files[current_row]
            self.status_label.setText("已移除圖片")
    
    def move_image_up(self):
        """上移圖片"""
        current_row = self.image_listbox.currentRow()
        if current_row > 0:
            # 交換檔案列表
            self.image_files[current_row], self.image_files[current_row - 1] = \
                self.image_files[current_row - 1], self.image_files[current_row]
            
            # 重新填充列表
            self.refresh_image_list()
            
            # 選中移動後的項目
            self.image_listbox.setCurrentRow(current_row - 1)
            self.status_label.setText("已上移圖片")
    
    def move_image_down(self):
        """下移圖片"""
        current_row = self.image_listbox.currentRow()
        if current_row >= 0 and current_row < len(self.image_files) - 1:
            # 交換檔案列表
            self.image_files[current_row], self.image_files[current_row + 1] = \
                self.image_files[current_row + 1], self.image_files[current_row]
            
            # 重新填充列表
            self.refresh_image_list()
            
            # 選中移動後的項目
            self.image_listbox.setCurrentRow(current_row + 1)
            self.status_label.setText("已下移圖片")
    
    def refresh_image_list(self):
        """刷新圖片列表顯示"""
        self.image_listbox.clear()
        for image_path in self.image_files:
            self.image_listbox.addItem(os.path.basename(image_path))
    
    def reverse_order(self):
        """反轉圖片順序"""
        if len(self.image_files) > 1:
            self.image_files.reverse()
            self.refresh_image_list()
            self.status_label.setText("已反轉圖片順序")
    
    def clear_images(self):
        self.image_files = []
        self.image_listbox.clear()
        self.status_label.setText("已清空所有圖片")
    
    def export_video(self):
        if not self.image_files:
            QMessageBox.critical(self, "錯誤", "請先選擇圖片檔案")
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self, "儲存影片", "", "MP4檔案 (*.mp4);;所有檔案 (*.*)"
        )
        
        if filename:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.export_btn.setEnabled(False)
            
            threading.Thread(target=self._export_worker, args=(filename,), daemon=True).start()
    
    def _export_worker(self, output_file):
        try:
            per_image_duration = self.duration_spinbox.value()
            total_duration = self.total_duration_spinbox.value()
            
            # 獲取選擇的比例
            ratio_text = self.ratio_combo.currentText()
            if "16:9" in ratio_text:
                target_ratio = (1920, 1080)  # YouTube標準
            elif "9:16" in ratio_text:
                target_ratio = (1080, 1920)  # Shorts/Reels
            elif "1:1" in ratio_text:
                target_ratio = (1080, 1080)  # 方形
            elif "4:3" in ratio_text:
                target_ratio = (1440, 1080)  # 傳統
            elif "21:9" in ratio_text:
                target_ratio = (2560, 1080)  # 電影
            else:
                target_ratio = None  # 原始比例

            fit_text = self.fit_combo.currentText()
            fit_mode = "cover" if "滿版裁切" in fit_text else "contain"
            
            if not self.image_files:
                raise Exception("沒有圖片檔案")
            
            # 計算循環次數
            one_cycle_duration = len(self.image_files) * per_image_duration
            cycles_needed = total_duration // one_cycle_duration
            remaining_time = total_duration % one_cycle_duration
            
            print(f"每張圖片時長: {per_image_duration}秒")
            print(f"總時長: {total_duration}秒")
            print(f"影片比例: {ratio_text}")
            print(f"目標尺寸: {target_ratio}")
            print(f"畫面適配: {fit_text}")
            print(f"一個循環: {one_cycle_duration}秒")
            print(f"需要循環: {cycles_needed}次")
            print(f"剩餘時間: {remaining_time}秒")
            
            # 臨時目錄
            temp_dir = tempfile.mkdtemp()
            
            try:
                # 生成圖片序列
                frame_count = 0
                
                # 完整循環
                for cycle in range(cycles_needed):
                    for image_path in self.image_files:
                        frame_path = os.path.join(temp_dir, f"frame_{frame_count:06d}.jpg")
                        
                        try:
                            # 處理圖片
                            if target_ratio:
                                # 調整比例
                                img = self.adjust_image_aspect_ratio(image_path, target_ratio, fit_mode=fit_mode)
                                if img:
                                    img.save(frame_path, 'JPEG', quality=95)
                                else:
                                    # 如果調整失敗，使用原始方法
                                    if image_path.lower().endswith('.png'):
                                        img = Image.open(image_path)
                                        if img.mode in ('RGBA', 'LA', 'P'):
                                            background = Image.new('RGB', img.size, (255, 255, 255))
                                            if img.mode == 'P':
                                                img = img.convert('RGBA')
                                            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                                            img = background
                                        else:
                                            img = img.convert('RGB')
                                        img.save(frame_path, 'JPEG', quality=95)
                                    else:
                                        shutil.copy2(image_path, frame_path)
                            else:
                                # 原始比例處理
                                if image_path.lower().endswith('.png'):
                                    img = Image.open(image_path)
                                    if img.mode in ('RGBA', 'LA', 'P'):
                                        background = Image.new('RGB', img.size, (255, 255, 255))
                                        if img.mode == 'P':
                                            img = img.convert('RGBA')
                                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                                        img = background
                                    else:
                                        img = img.convert('RGB')
                                    img.save(frame_path, 'JPEG', quality=95)
                                else:
                                    shutil.copy2(image_path, frame_path)
                            
                            frame_count += 1
                            
                        except Exception as e:
                            print(f"處理失敗 {os.path.basename(image_path)}: {e}")
                            continue
                
                # 剩餘時間
                if remaining_time > 0:
                    remaining_images = remaining_time // per_image_duration
                    for i in range(min(remaining_images, len(self.image_files))):
                        image_path = self.image_files[i]
                        frame_path = os.path.join(temp_dir, f"frame_{frame_count:06d}.jpg")
                        
                        try:
                            # 處理圖片
                            if target_ratio:
                                # 調整比例
                                img = self.adjust_image_aspect_ratio(image_path, target_ratio, fit_mode=fit_mode)
                                if img:
                                    img.save(frame_path, 'JPEG', quality=95)
                                else:
                                    # 如果調整失敗，使用原始方法
                                    if image_path.lower().endswith('.png'):
                                        img = Image.open(image_path)
                                        if img.mode in ('RGBA', 'LA', 'P'):
                                            background = Image.new('RGB', img.size, (255, 255, 255))
                                            if img.mode == 'P':
                                                img = img.convert('RGBA')
                                            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                                            img = background
                                        else:
                                            img = img.convert('RGB')
                                        img.save(frame_path, 'JPEG', quality=95)
                                    else:
                                        shutil.copy2(image_path, frame_path)
                            else:
                                # 原始比例處理
                                if image_path.lower().endswith('.png'):
                                    img = Image.open(image_path)
                                    if img.mode in ('RGBA', 'LA', 'P'):
                                        background = Image.new('RGB', img.size, (255, 255, 255))
                                        if img.mode == 'P':
                                            img = img.convert('RGBA')
                                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                                        img = background
                                    else:
                                        img = img.convert('RGB')
                                    img.save(frame_path, 'JPEG', quality=95)
                                else:
                                    shutil.copy2(image_path, frame_path)
                            
                            frame_count += 1
                            
                        except Exception as e:
                            print(f"處理失敗 {os.path.basename(image_path)}: {e}")
                            continue
                
                print(f"生成 {frame_count} 個幀，預期時長: {frame_count * per_image_duration}秒")
                
                # FFmpeg編碼
                ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
                if ffmpeg_path is None:
                    raise Exception("找不到 FFmpeg")
                
                cmd = [
                    ffmpeg_path, '-y',
                    '-framerate', f'1/{per_image_duration}',
                    '-i', os.path.join(temp_dir, 'frame_%06d.jpg'),
                    '-vf', 'scale=ceil(iw/2)*2:ceil(ih/2)*2',
                    '-c:v', 'libx264',
                    '-preset', 'medium',
                    '-crf', '23',
                    '-pix_fmt', 'yuv420p',
                    '-r', '24',
                    '-movflags', '+faststart',
                    output_file
                ]
                
                print("開始編碼...")
                result = subprocess.run(cmd, capture_output=True, text=True, 
                                      encoding='utf-8', errors='ignore')
                
                if result.returncode == 0:
                    print("✅ 影片製作成功！")
                    self.signals.finished.emit()
                else:
                    print("❌ 影片製作失敗")
                    print(f"錯誤: {result.stderr}")
                    self.signals.error.emit(f"影片製作失敗: {result.stderr}")
                
            finally:
                shutil.rmtree(temp_dir)
            
        except Exception as e:
            print(f"錯誤: {e}")
            self.signals.error.emit(f"處理失敗: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SimpleVideoCreator()
    window.show()
    sys.exit(app.exec())
