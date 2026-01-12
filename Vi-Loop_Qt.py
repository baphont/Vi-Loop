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
    """自定義時間軸畫布 - 單軌道多片段"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(100)
        self.setStyleSheet("background-color: #333333; border: 1px solid #555555;")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 單軌道多片段數據
        self.audio_segments = []  # [(start_time, end_time, audio_file, original_start, original_end), ...]
        self.total_duration = 0
        self.selected_segment = 0
        self.playback_position = 0
        
        # 拖拽相關
        self.dragging = False
        self.dragging_segment = None
        self.drag_start_x = 0
        self.drag_original_start = 0
        
        # 縮放相關
        self.zoom_level = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 5.0
        self.scroll_offset = 0
        
        # 鼠標交互
        self.setMouseTracking(True)
        
    def add_audio_segment(self, audio_file, start_time, end_time):
        """添加音訊片段"""
        segment = {
            'audio_file': audio_file,
            'original_start': start_time,
            'original_end': end_time,
            'duration': end_time - start_time,
            'color': self.get_segment_color(len(self.audio_segments))
        }
        
        # 計算在時間軸上的位置（追加到末尾）
        if self.audio_segments:
            last_end = max(seg['timeline_end'] for seg in self.audio_segments)
            segment['timeline_start'] = last_end
            segment['timeline_end'] = last_end + segment['duration']
        else:
            segment['timeline_start'] = 0
            segment['timeline_end'] = segment['duration']
        
        self.audio_segments.append(segment)
        self.calculate_total_duration()
        self.update_display()
    
    def get_segment_color(self, segment_index):
        """獲取片段顏色"""
        colors = [
            QColor(33, 150, 243),   # 藍色
            QColor(76, 175, 80),    # 綠色  
            QColor(255, 152, 0),    # 橙色
            QColor(156, 39, 176),   # 紫色
            QColor(244, 67, 54),    # 紅色
            QColor(0, 188, 212),    # 青色
            QColor(255, 235, 59),   # 黃色
            QColor(96, 125, 139),   # 藍灰色
        ]
        return colors[segment_index % len(colors)]
    
    def calculate_total_duration(self):
        """計算總時長"""
        self.total_duration = max(seg['timeline_end'] for seg in self.audio_segments) if self.audio_segments else 0
    
    def clear_all_segments(self):
        """清除所有片段"""
        self.audio_segments = []
        self.total_duration = 0
        self.selected_segment = 0
        self.playback_position = 0
        self.zoom_level = 1.0
        self.scroll_offset = 0
        self.update_display()
    
    def update_display(self):
        """更新顯示"""
        if not self.audio_segments or self.total_duration <= 0:
            self.setText("載入音訊後顯示時間軸")
            return
        
        # 創建時間軸圖像
        width = self.width()
        height = 100
        
        pixmap = QPixmap(width, height)
        pixmap.fill(QColor(51, 51, 51))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 繪製背景網格
        painter.setPen(QPen(QColor(85, 85, 85), 1))
        grid_spacing = int(50 * self.zoom_level)
        for i in range(0, width, grid_spacing):
            painter.drawLine(i, 0, i, height)
        
        # 計算可見範圍
        visible_start = self.scroll_offset / self.zoom_level
        visible_end = (self.scroll_offset + width) / self.zoom_level
        
        # 繪製時間軸主軌道
        track_y = 30
        track_height = 40
        
        # 繪製軌道背景
        painter.fillRect(0, track_y, width, track_height, QColor(26, 26, 26))
        
        # 繪製音訊片段
        for seg_idx, segment in enumerate(self.audio_segments):
            # 檢查片段是否在可見範圍內
            if segment['timeline_end'] < visible_start or segment['timeline_start'] > visible_end:
                continue
            
            # 計算繪製位置
            x1 = int((segment['timeline_start'] - visible_start) * self.zoom_level)
            x2 = int((segment['timeline_end'] - visible_start) * self.zoom_level)
            
            # 確保在可見區域內
            x1 = max(0, x1)
            x2 = min(width, x2)
            
            # 選中的片段用不同顏色
            if seg_idx == self.selected_segment:
                painter.fillRect(x1, track_y + 2, x2 - x1, track_height - 4, segment['color'])
                painter.setPen(QPen(QColor(255, 255, 255), 3))
                painter.drawRect(x1, track_y + 2, x2 - x1, track_height - 4)
            else:
                painter.fillRect(x1, track_y + 2, x2 - x1, track_height - 4, segment['color'])
                painter.setPen(QPen(QColor(255, 255, 255), 1))
                painter.drawRect(x1, track_y + 2, x2 - x1, track_height - 4)
            
            # 顯示片段信息 (如果空間足夠)
            if (x2 - x1) > 80:
                painter.setPen(QPen(QColor(255, 255, 255), 1))
                font = QFont("Microsoft JhengHei", 8)
                painter.setFont(font)
                
                # 顯示檔案名
                filename = os.path.basename(segment['audio_file'])
                if len(filename) > 15:
                    filename = filename[:12] + "..."
                
                mid_x = (x1 + x2) // 2
                painter.drawText(QRect(mid_x - 40, track_y + 8, 80, 15), 
                               Qt.AlignmentFlag.AlignCenter, filename)
                
                # 顯示時間
                time_text = f"{self.format_time(segment['original_start'])}-{self.format_time(segment['original_end'])}"
                painter.drawText(QRect(mid_x - 40, track_y + 25, 80, 15), 
                               Qt.AlignmentFlag.AlignCenter, time_text)
        
        # 繪製播放位置標記
        if self.playback_position > 0:
            x = int((self.playback_position - visible_start) * self.zoom_level)
            if 0 <= x <= width:
                painter.setPen(QPen(QColor(255, 87, 34), 2))
                painter.drawLine(x, 0, x, height)
        
        # 繪製時間標尺
        painter.setPen(QPen(QColor(255, 255, 255), 1))
        font = QFont("Microsoft JhengHei", 7)
        painter.setFont(font)
        
        # 每5秒顯示一次時間標記
        time_step = 5.0
        start_time = int(visible_start / time_step) * time_step
        
        for t in range(int(start_time), int(visible_end) + 1):
            x = int((t - visible_start) * self.zoom_level)
            if 0 <= x <= width:
                painter.drawLine(x, height - 10, x, height)
                if t % (time_step * 2) == 0:  # 每10秒顯示時間
                    time_text = f"{self.format_time(t)}"
                    painter.drawText(x - 20, height - 12, 40, 10, Qt.AlignmentFlag.AlignCenter, time_text)
        
        # 繪製縮放指示器
        painter.setPen(QPen(QColor(255, 255, 255), 1))
        font = QFont("Microsoft JhengHei", 8)
        painter.setFont(font)
        zoom_text = f"縮放: {self.zoom_level:.1f}x"
        painter.drawText(width - 80, 15, zoom_text)
        
        # 繪製操作提示
        if len(self.audio_segments) > 0:
            hint_text = "拖拽片段可重新排序"
            painter.drawText(10, 15, hint_text)
        
        painter.end()
        self.setPixmap(pixmap)
    
    def format_time(self, seconds):
        """格式化時間顯示"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def wheelEvent(self, event):
        """滑鼠滾輪事件 - 縮放"""
        # 計算縮放
        delta = event.angleDelta().y()
        if delta > 0:
            # 放大
            new_zoom = min(self.zoom_level * 1.1, self.max_zoom)
        else:
            # 縮小
            new_zoom = max(self.zoom_level / 1.1, self.min_zoom)
        
        # 以鼠標位置為中心進行縮放
        if self.total_duration > 0:
            mouse_x = event.position().x()
            mouse_time = (mouse_x + self.scroll_offset) / self.zoom_level
            
            self.zoom_level = new_zoom
            
            # 調整滾動偏移以保持鼠標位置不變
            new_mouse_x = mouse_time * self.zoom_level - mouse_x
            self.scroll_offset = max(0, min(new_mouse_x, self.total_duration * self.zoom_level - self.width()))
        
        self.update_display()
        event.accept()
    
    def mousePressEvent(self, event):
        """鼠標按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            mouse_x = event.position().x()
            click_time = (mouse_x + self.scroll_offset) / self.zoom_level
            
            # 檢查是否點擊了某個片段
            for seg_idx, segment in enumerate(self.audio_segments):
                if segment['timeline_start'] <= click_time <= segment['timeline_end']:
                    self.selected_segment = seg_idx
                    self.playback_position = click_time
                    
                    # 開始拖拽
                    self.dragging = True
                    self.dragging_segment = seg_idx
                    self.drag_start_x = mouse_x
                    self.drag_original_start = segment['timeline_start']
                    
                    self.update_display()
                    
                    # 通知父組件
                    if hasattr(self.parent(), 'on_timeline_position_changed'):
                        self.parent().on_timeline_position_changed(click_time, seg_idx)
                    return
            else:
                # 點擊空白處，取消選擇
                self.selected_segment = -1
                self.update_display()
        
        elif event.button() == Qt.MouseButton.MiddleButton:
            # 中鍵拖拽滾動
            self.dragging = True
            self.last_mouse_x = event.position().x()
    
    def mouseMoveEvent(self, event):
        """鼠標移動事件"""
        if self.dragging:
            mouse_x = event.position().x()
            
            if event.buttons() & Qt.MouseButton.LeftButton and self.dragging_segment is not None:
                # 拖拽片段重排
                self.drag_segment(mouse_x)
            elif event.buttons() & Qt.MouseButton.MiddleButton:
                # 中鍵拖拽滾動
                dx = mouse_x - self.last_mouse_x
                self.scroll_offset = max(0, min(self.scroll_offset - dx, 
                                              self.total_duration * self.zoom_level - self.width()))
                self.last_mouse_x = mouse_x
                self.update_display()
    
    def drag_segment(self, mouse_x):
        """拖拽片段到新位置"""
        if self.dragging_segment is None:
            return
        
        # 計算新的時間位置
        new_time = (mouse_x + self.scroll_offset) / self.zoom_level
        segment = self.audio_segments[self.dragging_segment]
        segment_duration = segment['duration']
        
        # 限制在有效範圍內
        new_start = max(0, min(new_time - segment_duration / 2, self.total_duration - segment_duration))
        new_end = new_start + segment_duration
        
        # 檢查是否與其他片段重疊
        can_move = True
        for i, other_segment in enumerate(self.audio_segments):
            if i == self.dragging_segment:
                continue
            
            if (new_start < other_segment['timeline_end'] and new_end > other_segment['timeline_start']):
                can_move = False
                break
        
        if can_move:
            # 更新片段位置
            segment['timeline_start'] = new_start
            segment['timeline_end'] = new_end
            
            # 重新排序片段（按時間順序）
            self.audio_segments.sort(key=lambda seg: seg['timeline_start'])
            
            # 更新選中的片段索引
            for i, seg in enumerate(self.audio_segments):
                if seg['audio_file'] == segment['audio_file'] and seg['original_start'] == segment['original_start']:
                    self.selected_segment = i
                    self.dragging_segment = i
                    break
            
            self.calculate_total_duration()
            self.update_display()
    
    def mouseReleaseEvent(self, event):
        """鼠標釋放事件"""
        if event.button() in [Qt.MouseButton.LeftButton, Qt.MouseButton.MiddleButton]:
            self.dragging = False
            self.dragging_segment = None
            
            # 通知父組件拖拽完成
            if hasattr(self.parent(), 'on_timeline_drag_finished'):
                self.parent().on_timeline_drag_finished()
    
    def get_segment_at_position(self, position):
        """獲取指定時間位置的片段"""
        for seg_idx, segment in enumerate(self.audio_segments):
            if segment['timeline_start'] <= position <= segment['timeline_end']:
                return seg_idx, segment
        return None, None
    
    def split_segment_at_position(self, position):
        """在指定位置分割片段"""
        seg_idx, segment = self.get_segment_at_position(position)
        if seg_idx is None:
            return False
        
        if segment['timeline_start'] >= position or segment['timeline_end'] <= position:
            return False
        
        # 計算分割點在原始音訊中的位置
        original_position = segment['original_start'] + (position - segment['timeline_start'])
        
        # 創建兩個新片段
        segment1 = {
            'audio_file': segment['audio_file'],
            'original_start': segment['original_start'],
            'original_end': original_position,
            'duration': original_position - segment['original_start'],
            'color': segment['color']
        }
        
        segment2 = {
            'audio_file': segment['audio_file'],
            'original_start': original_position,
            'original_end': segment['original_end'],
            'duration': segment['original_end'] - original_position,
            'color': self.get_segment_color(len(self.audio_segments) + 1)
        }
        
        # 設置時間軸位置
        segment1['timeline_start'] = segment['timeline_start']
        segment1['timeline_end'] = position
        
        segment2['timeline_start'] = position
        segment2['timeline_end'] = segment['timeline_end']
        
        # 替換原片段
        self.audio_segments.pop(seg_idx)
        self.audio_segments.insert(seg_idx, segment1)
        self.audio_segments.insert(seg_idx + 1, segment2)
        
        # 重新計算後續片段的位置
        self.recalculate_timeline_positions()
        
        return True
    
    def recalculate_timeline_positions(self):
        """重新計算時間軸位置（消除間隙）"""
        if not self.audio_segments:
            return
        
        # 按當前時間軸順序排列
        self.audio_segments.sort(key=lambda seg: seg['timeline_start'])
        
        # 消除間隙，讓片段緊密相連
        current_time = 0
        for segment in self.audio_segments:
            segment['timeline_start'] = current_time
            segment['timeline_end'] = current_time + segment['duration']
            current_time += segment['duration']
        
        self.calculate_total_duration()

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
        self.audio_files = []  # 多個音訊檔案
        self.image_files = []
        self.audio_segments = []  # 時間軸片段數據
        self.total_duration = 0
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
            QSplitter {
                background-color: #000000;
            }
            QSplitter::handle {
                background-color: #333333;
                width: 2px;
            }
            QSplitter::handle:hover {
                background-color: #555555;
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
                padding: 5px;
                border-radius: 3px;
                color: #FFFFFF;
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
                border-radius: 3px;
            }
            QListWidget::item {
                padding: 5px;
                border-radius: 3px;
            }
            QListWidget::item:selected {
                background-color: #4CAF50;
                color: #FFFFFF;
            }
            QLineEdit {
                background-color: #333333;
                border: 1px solid #555555;
                padding: 5px;
                border-radius: 3px;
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
                padding: 5px;
                border-radius: 3px;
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
        panel.setStyleSheet("""
            QFrame {
                background-color: #000000;
                border: none;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        # 音訊載入區域
        audio_frame = QFrame()
        audio_layout = QVBoxLayout(audio_frame)
        
        audio_title = QLabel("🎵 音訊檔案 (支援批量上傳)")
        audio_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        audio_layout.addWidget(audio_title)
        
        # 音訊檔案列表
        self.audio_listbox = QListWidget()
        self.audio_listbox.setMaximumHeight(80)
        audio_layout.addWidget(self.audio_listbox)
        
        # 音訊控制按鈕
        audio_buttons = QHBoxLayout()
        
        add_audio_btn = QPushButton("📁 批量新增音訊")
        add_audio_btn.clicked.connect(self.add_audio)
        audio_buttons.addWidget(add_audio_btn)
        
        remove_audio_btn = QPushButton("❌ 移除音訊")
        remove_audio_btn.clicked.connect(self.remove_selected_audio)
        audio_buttons.addWidget(remove_audio_btn)
        
        clear_audio_btn = QPushButton("🗑️ 清空全部")
        clear_audio_btn.clicked.connect(self.clear_all_audio)
        audio_buttons.addWidget(clear_audio_btn)
        
        audio_layout.addLayout(audio_buttons)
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
        timeline_controls.addWidget(self.play_btn)
        
        self.stop_audio_btn = QPushButton("⏹️ 停止")
        self.stop_audio_btn.clicked.connect(self.stop_audio)
        timeline_controls.addWidget(self.stop_audio_btn)
        
        timeline_controls.addSpacing(20)
        
        self.cut_btn = QPushButton("✂️ 剪斷")
        self.cut_btn.clicked.connect(self.cut_at_position)
        timeline_controls.addWidget(self.cut_btn)
        
        self.delete_btn = QPushButton("🗑️ 刪除選中")
        self.delete_btn.clicked.connect(self.delete_selected_segment)
        timeline_controls.addWidget(self.delete_btn)
        
        self.reset_btn = QPushButton("🔄 重置")
        self.reset_btn.clicked.connect(self.reset_timeline)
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
        control_layout.addWidget(preview_btn)
        
        stop_preview_btn = QPushButton("⏹️ 停止預覽")
        stop_preview_btn.clicked.connect(self.stop_preview_func)
        control_layout.addWidget(stop_preview_btn)
        
        export_btn = QPushButton("💾 輸出MP4")
        export_btn.clicked.connect(self.export_video)
        control_layout.addWidget(export_btn)
        
        layout.addWidget(control_frame)
        
        layout.addStretch()
        return panel
    
    def create_preview_panel(self):
        """創建預覽面板"""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #000000;
                border: none;
            }
        """)
        layout = QVBoxLayout(panel)
        
        preview_title = QLabel("🎬 預覽區域")
        preview_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        layout.addWidget(preview_title)
        
        self.preview_label = QLabel("拖曳影片檔案至此以開始\n輸出圖檔會以幀數自動命名\n若有問題可從右上連結詢問")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet("border-left: 1px solid #333333; padding: 20px;")
        layout.addWidget(self.preview_label, 1)
        
        return panel
    
    def add_audio(self):
        """新增音訊檔案 - 支援批量選擇"""
        file_types = [
            "音訊檔案 (*.mp3 *.wav *.m4a *.aac *.flac)",
            "所有檔案 (*.*)"
        ]
        
        filenames, _ = QFileDialog.getOpenFileNames(
            self, "選擇音訊檔案（可多選）", "", ";;".join(file_types)
        )
        
        if filenames:
            added_count = 0
            for filename in filenames:
                if filename not in self.audio_files:
                    self.audio_files.append(filename)
                    self.audio_listbox.addItem(os.path.basename(filename))
                    self.add_audio_segment_to_timeline(filename)
                    added_count += 1
            
            if added_count > 0:
                self.status_label.setText(f"已新增 {added_count} 個音訊檔案")
            else:
                self.status_label.setText("所有選擇的檔案都已存在")
    
    def add_audio_segment_to_timeline(self, audio_file):
        """將音訊檔案添加為時間軸片段"""
        try:
            # 獲取音訊長度
            audio_clip = AudioFileClip(audio_file)
            duration = audio_clip.duration
            audio_clip.close()
            
            # 添加到時間軸
            self.timeline_canvas.add_audio_segment(audio_file, 0, duration)
            
        except Exception as e:
            QMessageBox.critical(self, "錯誤", f"載入音訊失敗: {e}")
    
    def remove_selected_audio(self):
        """移除選中的音訊檔案"""
        current_row = self.audio_listbox.currentRow()
        if current_row >= 0:
            filename = self.audio_files[current_row]
            self.audio_listbox.takeItem(current_row)
            del self.audio_files[current_row]
            self.remove_audio_segments_from_timeline(filename)
            self.status_label.setText(f"已移除音訊，剩餘 {len(self.audio_files)} 個")
    
    def remove_audio_segments_from_timeline(self, audio_file):
        """從時間軸移除指定音訊檔案的所有片段"""
        segments_to_remove = []
        for i, segment in enumerate(self.timeline_canvas.audio_segments):
            if segment['audio_file'] == audio_file:
                segments_to_remove.append(i)
        
        # 從後往前刪除，避免索引變化
        for i in reversed(segments_to_remove):
            del self.timeline_canvas.audio_segments[i]
        
        self.timeline_canvas.recalculate_timeline_positions()
        self.timeline_canvas.update_display()
    
    def clear_all_audio(self):
        """清空所有音訊檔案"""
        self.audio_files = []
        self.audio_listbox.clear()
        self.timeline_canvas.clear_all_segments()
        self.status_label.setText("已清空所有音訊檔案")
    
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
    
    def update_timeline_display(self):
        """更新時間軸顯示"""
        self.timeline_canvas.update_display()
    
    def on_timeline_position_changed(self, position, segment_index):
        """時間軸位置改變回調"""
        self.playback_position = position
        self.selected_segment = segment_index
        self.update_time_display()
    
    def on_timeline_drag_finished(self):
        """拖拽完成回調"""
        self.timeline_canvas.recalculate_timeline_positions()
        self.update_time_display()
    
    def update_time_display(self):
        """更新時間顯示"""
        current_time = self.format_time(self.playback_position)
        total_time = self.format_time(self.timeline_canvas.total_duration)
        self.time_label.setText(f"{current_time} / {total_time}")
    
    def format_time(self, seconds):
        """格式化時間顯示"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    def stop_audio(self):
        """停止播放"""
        try:
            import pygame
            pygame.mixer.music.stop()
            self.playback_position = 0
            self.update_time_display()
            self.update_timeline_display()
            self.status_label.setText("已停止播放")
        except:
            pass
    
    def play_audio(self):
        """播放音訊"""
        if not self.timeline_canvas.audio_segments:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return
        
        # 播放選中的片段
        if self.selected_segment < 0 or self.selected_segment >= len(self.timeline_canvas.audio_segments):
            QMessageBox.warning(self, "警告", "請選擇要播放的片段")
            return
        
        segment = self.timeline_canvas.audio_segments[self.selected_segment]
        
        # 檢查檔案是否存在
        if not os.path.exists(segment['audio_file']):
            QMessageBox.warning(self, "錯誤", f"音訊檔案不存在: {segment['audio_file']}")
            return
        
        # 在新線程中播放音訊
        threading.Thread(target=self._play_audio_worker, args=(segment,), daemon=True).start()

    def _play_audio_worker(self, segment):
        """音訊播放工作線程"""
        try:
            import pygame
            import time
            
            # 初始化pygame mixer（如果尚未初始化）
            if not pygame.mixer.get_init():
                pygame.mixer.init()
                print("Pygame mixer 初始化完成")
            
            # 載入音訊
            print(f"正在載入音訊: {segment['audio_file']}")
            pygame.mixer.music.load(segment['audio_file'])
            print("音訊載入完成")
            
            # 計算播放位置（相對於原始音訊）
            play_position = self.playback_position - segment['timeline_start'] + segment['original_start']
            play_position = max(0, min(play_position, segment['original_end'] - segment['original_start']))
            
            print(f"開始播放，位置: {play_position:.2f}秒")
            
            # 設置播放位置並開始播放
            pygame.mixer.music.play(start=play_position)
            
            # 更新播放狀態
            QTimer.singleShot(0, lambda: self.status_label.setText("正在播放..."))
            
            # 播放循環
            start_time = play_position
            max_duration = segment['timeline_end'] - segment['timeline_start']
            
            while pygame.mixer.music.get_busy() and self.playback_position < segment['timeline_end']:
                # 計算當前播放位置
                current_play_time = start_time + pygame.mixer.music.get_pos() / 1000.0
                self.playback_position = min(segment['timeline_start'] + current_play_time - segment['original_start'], 
                                          segment['timeline_end'])
                
                # 更新顯示
                QTimer.singleShot(0, self.update_time_display)
                QTimer.singleShot(0, self.update_timeline_display)
                
                # 檢查是否需要停止
                time.sleep(0.1)
            
            # 播放結束
            QTimer.singleShot(0, lambda: self.status_label.setText("播放完成"))
            print("播放完成")
            
        except ImportError as e:
            print(f"模組錯誤: {e}")
            QTimer.singleShot(0, lambda: QMessageBox.critical(self, "錯誤", f"播放失敗: 請安裝pygame模組\n\n執行: py -3.11 -m pip install pygame"))
            QTimer.singleShot(0, lambda: self.status_label.setText("缺少pygame模組"))
        except Exception as e:
            print(f"播放錯誤: {e}")
            QTimer.singleShot(0, lambda: QMessageBox.critical(self, "錯誤", f"播放失敗: {e}"))
            QTimer.singleShot(0, lambda: self.status_label.setText("播放失敗"))

    def cut_at_position(self):
        """在當前位置剪斷音訊"""
        if not self.timeline_canvas.audio_segments:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return

        # 在當前位置分割片段
        if self.timeline_canvas.split_segment_at_position(self.playback_position):
            self.status_label.setText(f"已在 {self.format_time(self.playback_position)} 處剪斷")
        else:
            QMessageBox.warning(self, "警告", "無法在此位置剪斷")

    def delete_selected_segment(self):
        """刪除選中的片段"""
        if not self.timeline_canvas.audio_segments:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return

        if self.selected_segment < 0 or self.selected_segment >= len(self.timeline_canvas.audio_segments):
            QMessageBox.warning(self, "警告", "請選擇要刪除的片段")
            return

        if len(self.timeline_canvas.audio_segments) == 1:
            QMessageBox.warning(self, "警告", "不能刪除最後一個片段")
            return

        # 刪除選中的片段
        del self.timeline_canvas.audio_segments[self.selected_segment]

        # 重新計算位置
        self.timeline_canvas.recalculate_timeline_positions()

        # 調整選中索引
        if self.selected_segment >= len(self.timeline_canvas.audio_segments):
            self.selected_segment = len(self.timeline_canvas.audio_segments) - 1

        self.update_timeline_display()
        self.status_label.setText("已刪除選中片段")

    def reset_timeline(self):
        """重置時間軸"""
        if not self.audio_files:
            QMessageBox.warning(self, "警告", "請先載入音訊檔案")
            return

        # 清空現有片段
        self.timeline_canvas.clear_all_segments()

        # 重新添加所有音訊檔案
        for audio_file in self.audio_files:
            self.add_audio_segment_to_timeline(audio_file)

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
        if not self.audio_files:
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
            
            # 收集所有音訊片段
            all_audio_clips = []
            
            for segment in self.timeline_canvas.audio_segments:
                segment_clip = AudioFileClip(segment['audio_file']).subclip(segment['original_start'], segment['original_end'])
                all_audio_clips.append(segment_clip)
            
            if all_audio_clips:
                # 串接所有音訊片段
                final_audio = mp.concatenate_audioclips(all_audio_clips)
                audio_duration = final_audio.duration
            else:
                QMessageBox.critical(self, "錯誤", "沒有可用的音訊片段")
                return
            
            # 創建圖片片段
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
            final_audio.close()
            for clip in all_audio_clips:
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
