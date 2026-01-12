import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QFrame,
    QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLineEdit, QFileDialog, QSlider, QSpinBox,
    QMessageBox, QSplitter, QScrollArea, QStyle
)
from PySide6.QtCore import Qt, QSize, QThread, Signal, QTimer, QRect, QPoint
from PySide6.QtGui import QPixmap, QImage, QIcon, QFont, QPalette, QColor, QPainter, QPen, QBrush
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsItem
import cv2
from PIL import Image, ImageQt
import moviepy.editor as mp
from moviepy.audio.io.AudioFileClip import AudioFileClip
import threading
import tempfile

class TimelineCanvas(QLabel):
    """自定義時間軸畫布"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(80)
        self.setStyleSheet("background-color: #333333; border: 1px solid #555555;")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 時間軸數據
        self.audio_segments = []
        self.audio_duration = 0
        self.selected_segment = 0
        self.playback_position = 0
        
        # 鼠標交互
        self.setMouseTracking(True)
        self.dragging = False
        
    def set_timeline_data(self, segments, duration, selected_segment, playback_position):
        """設置時間軸數據"""
        self.audio_segments = segments
        self.audio_duration = duration
        self.selected_segment = selected_segment
        self.playback_position = playback_position
        self.update_display()
    
    def update_display(self):
        """更新顯示"""
        if self.audio_duration <= 0:
            self.setText("載入音訊後顯示時間軸")
            return
        
        # 創建時間軸圖像
        width = self.width()
        height = 80
        
        pixmap = QPixmap(width, height)
        pixmap.fill(QColor(51, 51, 51))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 繪製背景網格
        painter.setPen(QPen(QColor(85, 85, 85), 1))
        for i in range(0, width, 50):
            painter.drawLine(i, 0, i, height)
        
        # 繪製音訊片段
        for i, (start, end) in enumerate(self.audio_segments):
            x1 = int((start / self.audio_duration) * width)
            x2 = int((end / self.audio_duration) * width)
            
            # 選中的片段用不同顏色
            color = QColor(76, 175, 80) if i == self.selected_segment else QColor(33, 150, 243)
            
            painter.fillRect(x1, 20, x2 - x1, 40, color)
            painter.setPen(QPen(QColor(255, 255, 255), 1))
            painter.drawRect(x1, 20, x2 - x1, 40)
            
            # 顯示片段時間
            painter.setPen(QPen(QColor(255, 255, 255), 1))
            font = QFont("Microsoft JhengHei", 8)
            painter.setFont(font)
            
            mid_x = (x1 + x2) // 2
            time_text = f"{self.format_time(start)} - {self.format_time(end)}"
            painter.drawText(QRect(mid_x - 50, 25, 100, 30), Qt.AlignmentFlag.AlignCenter, time_text)
        
        # 繪製播放位置標記
        if self.playback_position > 0:
            x = int((self.playback_position / self.audio_duration) * width)
            painter.setPen(QPen(QColor(255, 87, 34), 2))
            painter.drawLine(x, 0, x, height)
        
        painter.end()
        self.setPixmap(pixmap)
    
    def format_time(self, seconds):
        """格式化時間顯示"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def mousePressEvent(self, event):
        """鼠標按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.update_position_from_mouse(event.position().x())
    
    def mouseMoveEvent(self, event):
        """鼠標移動事件"""
        if self.dragging and event.buttons() & Qt.MouseButton.LeftButton:
            self.update_position_from_mouse(event.position().x())
    
    def mouseReleaseEvent(self, event):
        """鼠標釋放事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
    
    def update_position_from_mouse(self, mouse_x):
        """根據鼠標位置更新播放位置"""
        if self.audio_duration <= 0:
            return
        
        width = self.width()
        click_time = (mouse_x / width) * self.audio_duration
        click_time = max(0, min(click_time, self.audio_duration))
        
        # 找到點擊的片段
        for i, (start, end) in enumerate(self.audio_segments):
            if start <= click_time <= end:
                self.selected_segment = i
                self.playback_position = click_time
                self.update_display()
                
                # 通知父組件
                if hasattr(self.parent(), 'on_timeline_position_changed'):
                    self.parent().on_timeline_position_changed(click_time, i)
                break

class VideoCreatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vi-Loop 影音合成器")
        self.setGeometry(100, 100, 1350, 800)
        self.setAcceptDrops(True)
        
        # 設置深色主題
        self.setup_dark_theme()
        
        # 設置視窗圖標
        self.setWindowIcon(QApplication.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        
        # 初始化變數
        self.audio_file = None
        self.image_files = []
        self.audio_segments = []
        self.audio_duration = 0
        self.selected_segment = 0
        self.playback_position = 0
        self.preview_thread = None
        self.stop_preview = False
        
        # 設置UI
        self.setup_ui()
        
    def setup_dark_theme(self):
        """設置深色主題"""
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #000000;
                color: #FFFFFF;
            }
            QFrame {
                border: 1px solid #333333;
                background-color: #1a1a1a;
                border-radius: 4px;
            }
            QLabel {
                color: #FFFFFF;
                background-color: transparent;
            }
            QPushButton {
                background-color: #333333;
                border: 1px solid #555555;
                padding: 8px 16px;
                border-radius: 4px;
                color: #FFFFFF;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #555555;
            }
            QPushButton:pressed {
                background-color: #444444;
            }
            QListWidget {
                background-color: #333333;
                border: 1px solid #555555;
                border-radius: 4px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 3px;
            }
            QListWidget::item:selected {
                background-color: #4CAF50;
                color: #FFFFFF;
            }
            QLineEdit {
                background-color: #333333;
                border: 1px solid #555555;
                padding: 8px;
                border-radius: 4px;
                color: #FFFFFF;
            }
            QSlider::groove:horizontal {
                height: 8px;
                background: #333333;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #FFFFFF;
                border: 1px solid #555555;
                width: 18px;
                margin: -2px 0;
                border-radius: 9px;
            }
            QSpinBox {
                background-color: #333333;
                border: 1px solid #555555;
                padding: 8px;
                border-radius: 4px;
                color: #FFFFFF;
            }
        """)
        
        # 設置應用程式調色板
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(0, 0, 0))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Base, QColor(51, 51, 51))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(26, 26, 26))
        palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Button, QColor(51, 51, 51))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(76, 175, 80))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        self.setPalette(palette)
    
    def setup_ui(self):
        """設置用戶界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # 頂部連結欄
        top_bar = QFrame()
        top_bar.setFixedHeight(30)
        top_bar.setStyleSheet("border: none; background-color: #000000;")
        
        link_label = QLabel('<a href="https://linktr.ee/tori.kira" style="color: #FFFFFF; text-decoration: none;">https://linktr.ee/tori.kira</a>')
        link_label.setOpenExternalLinks(True)
        link_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        link_label.setStyleSheet("padding-right: 12px;")
        
        top_layout = QHBoxLayout(top_bar)
        top_layout.addStretch()
        top_layout.addWidget(link_label)
        
        main_layout.addWidget(top_bar)
        
        # 分割器 - 左側控制面板，右側預覽區域
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter, 1)
        
        # 左側控制面板
        left_panel = self.create_control_panel()
        splitter.addWidget(left_panel)
        
        # 右側預覽區域
        right_panel = self.create_preview_panel()
        splitter.addWidget(right_panel)
        
        # 設置分割器比例
        splitter.setSizes([900, 450])
        
        # 狀態欄
        self.status_label = QLabel("🚀 準備就緒")
        self.status_label.setStyleSheet("padding: 8px; background-color: #1a1a1a; border-radius: 4px;")
        main_layout.addWidget(self.status_label)
        
        # 隱藏狀態欄
        self.statusBar().hide()
    
    def create_control_panel(self):
        """創建控制面板"""
        panel = QFrame()
        panel.setMaximumWidth(900)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        # 音訊載入區域
        audio_frame = QFrame()
        audio_layout = QVBoxLayout(audio_frame)
        
        audio_title = QLabel("🎵 音訊檔案")
        audio_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        audio_layout.addWidget(audio_title)
        
        audio_content = QHBoxLayout()
        self.audio_label = QLabel("尚未選擇音訊檔案")
        self.audio_label.setStyleSheet("color: #cccccc;")
        audio_content.addWidget(self.audio_label)
        
        audio_btn = QPushButton("📁 選擇音訊檔案")
        audio_btn.clicked.connect(self.load_audio)
        audio_content.addWidget(audio_btn)
        
        audio_layout.addLayout(audio_content)
        layout.addWidget(audio_frame)
        
        # 圖片載入區域
        image_frame = QFrame()
        image_layout = QVBoxLayout(image_frame)
        
        image_title = QLabel("🖼️ 圖片檔案 (5-8張)")
        image_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        image_layout.addWidget(image_title)
        
        self.image_listbox = QListWidget()
        self.image_listbox.setMaximumHeight(120)
        image_layout.addWidget(self.image_listbox)
        
        image_buttons = QHBoxLayout()
        add_btn = QPushButton("➕ 新增圖片")
        add_btn.clicked.connect(self.add_images)
        image_buttons.addWidget(add_btn)
        
        remove_btn = QPushButton("❌ 清除選中")
        remove_btn.clicked.connect(self.remove_selected_image)
        image_buttons.addWidget(remove_btn)
        
        image_layout.addLayout(image_buttons)
        layout.addWidget(image_frame)
        
        # 設定區域
        settings_frame = QFrame()
        settings_layout = QHBoxLayout(settings_frame)
        
        settings_layout.addWidget(QLabel("⚙️ 每張圖片顯示時間:"))
        
        self.duration_spinbox = QSpinBox()
        self.duration_spinbox.setRange(1, 60)
        self.duration_spinbox.setValue(10)
        self.duration_spinbox.setSuffix(" 秒")
        settings_layout.addWidget(self.duration_spinbox)
        
        settings_layout.addStretch()
        layout.addWidget(settings_frame)
        
        # 時間軸編輯區域
        timeline_frame = QFrame()
        timeline_layout = QVBoxLayout(timeline_frame)
        
        timeline_title = QLabel("🎵 音軌時間軸編輯")
        timeline_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        timeline_layout.addWidget(timeline_title)
        
        # 時間軸畫布
        self.timeline_canvas = TimelineCanvas()
        timeline_layout.addWidget(self.timeline_canvas)
        
        # 時間軸控制按鈕
        timeline_controls = QHBoxLayout()
        
        self.play_btn = QPushButton("▶️ 播放")
        self.play_btn.clicked.connect(self.play_audio)
        self.play_btn.setStyleSheet("background-color: #4CAF50;")
        timeline_controls.addWidget(self.play_btn)
        
        self.stop_audio_btn = QPushButton("⏹️ 停止")
        self.stop_audio_btn.clicked.connect(self.stop_audio)
        self.stop_audio_btn.setStyleSheet("background-color: #f44336;")
        timeline_controls.addWidget(self.stop_audio_btn)
        
        timeline_controls.addSpacing(20)
        
        self.cut_btn = QPushButton("✂️ 剪斷")
        self.cut_btn.clicked.connect(self.cut_at_position)
        self.cut_btn.setStyleSheet("background-color: #FF9800;")
        timeline_controls.addWidget(self.cut_btn)
        
        self.delete_btn = QPushButton("🗑️ 刪除選中")
        self.delete_btn.clicked.connect(self.delete_selected_segment)
        self.delete_btn.setStyleSheet("background-color: #f44336;")
        timeline_controls.addWidget(self.delete_btn)
        
        self.reset_btn = QPushButton("🔄 重置")
        self.reset_btn.clicked.connect(self.reset_timeline)
        self.reset_btn.setStyleSheet("background-color: #2196F3;")
        timeline_controls.addWidget(self.reset_btn)
        
        timeline_controls.addStretch()
        
        self.time_label = QLabel("00:00 / 00:00")
        timeline_controls.addWidget(self.time_label)
        
        timeline_layout.addLayout(timeline_controls)
        layout.addWidget(timeline_frame)
        
        # 控制按鈕區域
        control_frame = QFrame()
        control_layout = QHBoxLayout(control_frame)
        
        preview_btn = QPushButton("👁️ 預覽影片")
        preview_btn.clicked.connect(self.preview_video)
        preview_btn.setStyleSheet("background-color: #4CAF50; padding: 12px 24px; font-size: 14px;")
        control_layout.addWidget(preview_btn)
        
        stop_preview_btn = QPushButton("⏹️ 停止預覽")
        stop_preview_btn.clicked.connect(self.stop_preview_func)
        stop_preview_btn.setStyleSheet("background-color: #f44336; padding: 12px 24px; font-size: 14px;")
        control_layout.addWidget(stop_preview_btn)
        
        export_btn = QPushButton("💾 輸出MP4")
        export_btn.clicked.connect(self.export_video)
        export_btn.setStyleSheet("background-color: #2196F3; padding: 12px 24px; font-size: 14px;")
        control_layout.addWidget(export_btn)
        
        layout.addWidget(control_frame)
        
        layout.addStretch()
        return panel
    
    def create_preview_panel(self):
        """創建預覽面板"""
        panel = QFrame()
        layout = QVBoxLayout(panel)
        
        preview_title = QLabel("🎬 預覽區域")
        preview_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        layout.addWidget(preview_title)
        
        self.preview_label = QLabel("拖曳影片檔案至此以開始\n輸出圖檔會以幀數自動命名\n若有問題可從右上連結詢問")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("border-left: 1px solid #333333; padding: 20px;")
        layout.addWidget(self.preview_label, 1)
        
        return panel
    
    def load_audio(self):
        """載入音訊檔案"""
        file_types = [
            "音訊檔案 (*.mp3 *.wav *.m4a *.aac *.flac)",
            "所有檔案 (*.*)"
        ]
        
        filename, _ = QFileDialog.getOpenFileName(
            self, "選擇音訊檔案", "", ";;".join(file_types)
        )
        
        if filename:
            self.audio_file = filename
            self.audio_label.setText(f"已選擇: {os.path.basename(filename)}")
            self.status_label.setText(f"已載入音訊: {os.path.basename(filename)}")
            self.initialize_timeline()
    
    def add_images(self):
        """新增圖片檔案"""
        file_types = [
            "圖片檔案 (*.jpg *.jpeg *.png *.bmp *.gif)",
            "所有檔案 (*.*)"
        ]
        
        filenames, _ = QFileDialog.getOpenFileNames(
            self, "選擇圖片檔案", "", ";;".join(file_types)
        )
        
        if filenames:
            for filename in filenames:
                if filename not in self.image_files:
                    self.image_files.append(filename)
                    self.image_listbox.addItem(os.path.basename(filename))
            
            self.status_label.setText(f"已新增 {len(filenames)} 張圖片，總共 {len(self.image_files)} 張")
    
    def remove_selected_image(self):
        """移除選中的圖片"""
        current_row = self.image_listbox.currentRow()
        if current_row >= 0:
            self.image_listbox.takeItem(current_row)
            del self.image_files[current_row]
            self.status_label.setText(f"已移除圖片，剩餘 {len(self.image_files)} 張")
    
    def initialize_timeline(self):
        """初始化時間軸"""
        try:
            # 獲取音訊長度
            audio_clip = AudioFileClip(self.audio_file)
            self.audio_duration = audio_clip.duration
            audio_clip.close()
            
            # 初始化為單一完整片段
            self.audio_segments = [(0, self.audio_duration)]
            self.selected_segment = 0
            
            # 更新時間軸顯示
            self.update_timeline_display()
            self.update_time_display()
            
            self.status_label.setText(f"音訊載入完成，時長: {self.format_time(self.audio_duration)}")
            
        except Exception as e:
            QMessageBox.critical(self, "錯誤", f"載入音訊失敗: {e}")
    
    def update_timeline_display(self):
        """更新時間軸顯示"""
        self.timeline_canvas.set_timeline_data(
            self.audio_segments,
            self.audio_duration,
            self.selected_segment,
            self.playback_position
        )
    
    def on_timeline_position_changed(self, position, segment_index):
        """時間軸位置改變回調"""
        self.playback_position = position
        self.selected_segment = segment_index
        self.update_time_display()
    
    def update_time_display(self):
        """更新時間顯示"""
        current_time = self.format_time(self.playback_position)
        total_time = self.format_time(self.audio_duration)
        self.time_label.setText(f"{current_time} / {total_time}")
    
    def format_time(self, seconds):
        """格式化時間顯示"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def play_audio(self):
        """播放音訊"""
        if not self.audio_file or not self.audio_segments:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return
        
        # 在新線程中播放音訊
        threading.Thread(target=self._play_audio_worker, daemon=True).start()
    
    def _play_audio_worker(self):
        """音訊播放工作線程"""
        try:
            import pygame
            
            # 初始化pygame mixer
            pygame.mixer.init()
            
            # 載入音訊
            pygame.mixer.music.load(self.audio_file)
            
            # 設置播放位置
            pygame.mixer.music.play(start=self.playback_position)
            
            # 更新播放狀態
            self.status_label.setText("正在播放...")
            
            # 播放循環
            start_time = self.playback_position
            while pygame.mixer.music.get_busy() and self.playback_position < self.audio_duration:
                self.playback_position = min(start_time + pygame.mixer.music.get_pos() / 1000.0, 
                                          self.audio_duration)
                
                # 更新顯示
                QTimer.singleShot(0, self.update_time_display)
                
                threading.Event().wait(0.1)
            
            # 播放結束
            self.status_label.setText("播放完成")
            
        except Exception as e:
            QMessageBox.critical(self, "錯誤", f"播放失敗: {e}")
    
    def stop_audio(self):
        """停止播放"""
        try:
            import pygame
            pygame.mixer.music.stop()
            self.playback_position = 0
            self.update_time_display()
            self.status_label.setText("已停止播放")
        except:
            pass
    
    def cut_at_position(self):
        """在當前位置剪斷音訊"""
        if not self.audio_segments:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return
        
        if self.playback_position <= 0 or self.playback_position >= self.audio_duration:
            QMessageBox.warning(self, "警告", "請在有效時間範圍內剪斷")
            return
        
        # 找到當前位置所在的片段
        for i, (start, end) in enumerate(self.audio_segments):
            if start < self.playback_position < end:
                # 分割片段
                new_segments = self.audio_segments[:i] + [
                    (start, self.playback_position),
                    (self.playback_position, end)
                ] + self.audio_segments[i+1:]
                
                self.audio_segments = new_segments
                self.selected_segment = i + 1  # 選中新片段的開始
                
                self.update_timeline_display()
                self.status_label.setText(f"已在 {self.format_time(self.playback_position)} 處剪斷")
                break
    
    def delete_selected_segment(self):
        """刪除選中的片段"""
        if not self.audio_segments:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return
        
        if len(self.audio_segments) == 1:
            QMessageBox.warning(self, "警告", "不能刪除最後一個片段")
            return
        
        # 刪除選中的片段
        del self.audio_segments[self.selected_segment]
        
        # 調整選中索引
        if self.selected_segment >= len(self.audio_segments):
            self.selected_segment = len(self.audio_segments) - 1
        
        self.update_timeline_display()
        self.status_label.setText("已刪除選中片段")
    
    def reset_timeline(self):
        """重置時間軸"""
        if not self.audio_file:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return
        
        self.initialize_timeline()
        self.status_label.setText("時間軸已重置")
    
    def preview_video(self):
        """預覽影片"""
        QMessageBox.information(self, "提示", "預覽功能開發中...")
    
    def stop_preview_func(self):
        """停止預覽"""
        self.stop_preview = True
        self.status_label.setText("已停止預覽")
    
    def export_video(self):
        """輸出影片"""
        if not self.audio_file:
            QMessageBox.critical(self, "錯誤", "請先選擇音訊檔案")
            return
        
        if len(self.image_files) < 5:
            QMessageBox.critical(self, "錯誤", "請至少選擇5張圖片")
            return
        
        if len(self.image_files) > 8:
            QMessageBox.critical(self, "錯誤", "最多只能選擇8張圖片")
            return
        
        # 選擇輸出檔案
        filename, _ = QFileDialog.getSaveFileName(
            self, "儲存影片", "", "MP4檔案 (*.mp4);;所有檔案 (*.*)"
        )
        
        if filename:
            self.status_label.setText("正在製作影片...")
            # 在新線程中運行影片製作
            threading.Thread(target=self._export_worker, args=(filename,), daemon=True).start()
    
    def _export_worker(self, output_file):
        """影片輸出工作線程"""
        try:
            duration = self.duration_spinbox.value()
            
            if not self.audio_segments:
                # 使用原始音訊
                audio_clip = AudioFileClip(self.audio_file)
                audio_duration = audio_clip.duration
                image_clips = []
                current_time = 0
                
                while current_time < audio_duration:
                    for image_path in self.image_files:
                        if current_time >= audio_duration:
                            break
                        
                        actual_duration = min(duration, audio_duration - current_time)
                        img_clip = mp.ImageClip(image_path, duration=actual_duration)
                        img_clip = img_clip.resize((1920, 1080))
                        image_clips.append(img_clip)
                        current_time += actual_duration
                
                video_clip = mp.concatenate_videoclips(image_clips)
                video_clip = video_clip.set_audio(audio_clip)
            else:
                # 使用剪輯後的音訊片段
                audio_clips = []
                for start, end in self.audio_segments:
                    segment_clip = AudioFileClip(self.audio_file).subclip(start, end)
                    audio_clips.append(segment_clip)
                
                final_audio = mp.concatenate_audioclips(audio_clips)
                audio_duration = final_audio.duration
                
                image_clips = []
                current_time = 0
                
                while current_time < audio_duration:
                    for image_path in self.image_files:
                        if current_time >= audio_duration:
                            break
                        
                        actual_duration = min(duration, audio_duration - current_time)
                        img_clip = mp.ImageClip(image_path, duration=actual_duration)
                        img_clip = img_clip.resize((1920, 1080))
                        image_clips.append(img_clip)
                        current_time += actual_duration
                
                video_clip = mp.concatenate_videoclips(image_clips)
                video_clip = video_clip.set_audio(final_audio)
            
            # 輸出影片
            video_clip.write_videofile(
                output_file,
                fps=24,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            
            # 清理資源
            video_clip.close()
            if 'audio_clip' in locals():
                audio_clip.close()
            if 'final_audio' in locals():
                final_audio.close()
            if 'audio_clips' in locals():
                for clip in audio_clips:
                    clip.close()
            for clip in image_clips:
                clip.close()
            
            self.status_label.setText(f"影片已儲存: {os.path.basename(output_file)}")
            QMessageBox.information(self, "完成", f"影片已成功儲存至:\n{output_file}")
            
        except Exception as e:
            QMessageBox.critical(self, "錯誤", f"影片製作失敗: {e}")
            self.status_label.setText("影片製作失敗")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VideoCreatorApp()
    window.show()
    sys.exit(app.exec())
