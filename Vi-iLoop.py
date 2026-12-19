from jc_i18n import msg as ui_text, tr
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
import tempfile
import shutil
from vi_runtime import transcode, mp4_output, options
from pathlib import Path
from PIL import ImageOps
from PIL import Image

class WorkerSignals(QObject):
    """工作線程信號"""
    finished = Signal()
    error = Signal(str)
    status = Signal(str)

class SimpleVideoCreator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(920, 760)
        self.setWindowTitle("Vi-iLoop｜JC.WAAKU")
        self.image_files = []
        self.signals = WorkerSignals()

        self.setup_ui()
        self.setup_dark_theme()
        self.setup_signals()
        from vi_runtime import finish_window
        finish_window(self,self.export_btn,ui_text('Vi-iLoop\u3000圖片輪播'))
        from jc_theme import install
        install(self,"Vi-iLoop")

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
        QMessageBox.information(self, ui_text('成功'), ui_text('影片製作完成！'))

    def on_error(self, error_msg):
        """錯誤處理"""
        self.progress_bar.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.critical(self, ui_text('錯誤'), ui_text('影片製作失敗: {}').format(f'{error_msg}'))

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
        url_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        url_layout.addWidget(url_label)

        layout.addLayout(url_layout)

        # 圖片列表和按鈕的水平佈局
        list_button_layout = QHBoxLayout()

        # 圖片列表
        list_frame = QFrame()
        list_layout = QVBoxLayout(list_frame)

        list_title = QLabel(ui_text('📁 圖片檔案'))
        list_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        list_layout.addWidget(list_title)

        self.image_listbox = QListWidget()
        self.image_listbox.setMinimumHeight(176)
        self.image_listbox.setMinimumWidth(330)  # 限制寬度
        self.image_listbox.setMaximumHeight(300)  # 設置最大高度
        list_layout.addWidget(self.image_listbox)

        list_button_layout.addWidget(list_frame)

        # 按鈕區域
        button_frame = QFrame()
        button_layout = QVBoxLayout(button_frame)

        button_title = QLabel(ui_text('🎛️ 操作'))
        button_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        button_layout.addWidget(button_title)

        add_btn = QPushButton(ui_text('📁 新增圖片'))
        add_btn.clicked.connect(self.add_images)
        button_layout.addWidget(add_btn)

        up_btn = QPushButton(ui_text('⬆️ 上移'))
        up_btn.clicked.connect(self.move_image_up)
        button_layout.addWidget(up_btn)

        down_btn = QPushButton(ui_text('⬇️ 下移'))
        down_btn.clicked.connect(self.move_image_down)
        button_layout.addWidget(down_btn)

        reverse_btn = QPushButton(ui_text('🔄 反轉順序'))
        reverse_btn.clicked.connect(self.reverse_order)
        button_layout.addWidget(reverse_btn)

        remove_btn = QPushButton(ui_text('🗑️ 移除'))
        remove_btn.clicked.connect(self.remove_selected_image)
        button_layout.addWidget(remove_btn)

        clear_btn = QPushButton(ui_text('🔄 清空'))
        clear_btn.clicked.connect(self.clear_images)
        button_layout.addWidget(clear_btn)

        button_layout.addStretch()
        list_button_layout.addWidget(button_frame)

        layout.addLayout(list_button_layout)

        # 設置
        settings_frame = QFrame()
        settings_layout = QVBoxLayout(settings_frame)

        settings_title = QLabel(ui_text('⚙️ 設置'))
        settings_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        settings_layout.addWidget(settings_title)

        # 影片比例
        ratio_layout = QHBoxLayout()
        ratio_layout.addWidget(QLabel(ui_text('影片比例:')))
        self.ratio_combo = QComboBox()
        self.ratio_combo.addItems([
            ui_text('16:9 (YouTube標準)'),
            "9:16 (Shorts/Reels)",
            ui_text('1:1 (方形)'),
            ui_text('4:3 (傳統)'),
            ui_text('21:9 (電影)'),
            ui_text('原始比例')
        ])
        self.ratio_combo.setCurrentText(ui_text('16:9 (YouTube標準)'))
        ratio_layout.addWidget(self.ratio_combo)
        ratio_layout.addStretch()
        settings_layout.addLayout(ratio_layout)

        # 畫面適配
        fit_layout = QHBoxLayout()
        fit_layout.addWidget(QLabel(ui_text('畫面適配:')))
        self.fit_combo = QComboBox()
        self.fit_combo.addItems([
            ui_text('黑邊鋪滿 (不裁切)'),
            ui_text('滿版裁切 (無黑邊)')
        ])
        self.fit_combo.setCurrentText(ui_text('黑邊鋪滿 (不裁切)'))
        fit_layout.addWidget(self.fit_combo)
        fit_layout.addStretch()
        settings_layout.addLayout(fit_layout)

        # 每張圖片時長
        duration_layout = QHBoxLayout()
        duration_layout.addWidget(QLabel(ui_text('每張圖片時長:')))
        self.duration_spinbox = QSpinBox()
        self.duration_spinbox.setRange(1, 60)
        self.duration_spinbox.setValue(5)
        self.duration_spinbox.setSuffix(ui_text(' 秒'))
        duration_layout.addWidget(self.duration_spinbox)
        duration_layout.addStretch()
        settings_layout.addLayout(duration_layout)

        # 總時長
        total_layout = QHBoxLayout()
        total_layout.addWidget(QLabel(ui_text('影片總時長:')))
        self.total_duration_spinbox = QSpinBox()
        self.total_duration_spinbox.setRange(1, 3600)
        self.total_duration_spinbox.setValue(35)
        self.total_duration_spinbox.setSuffix(ui_text(' 秒'))
        total_layout.addWidget(self.total_duration_spinbox)
        total_layout.addStretch()
        self.encoder = options()
        total_layout.addWidget(self.encoder)
        settings_layout.addLayout(total_layout)

        self.plan = QLabel()
        self.plan.setStyleSheet('color:#71D68A;padding:6px;font-weight:600')
        settings_layout.addWidget(self.plan)
        self.total_duration_spinbox.valueChanged.connect(self.refresh_plan)
        self.duration_spinbox.valueChanged.connect(self.refresh_plan)
        self.refresh_plan()
        layout.addWidget(settings_frame)

        # 進度條
        progress_frame = QFrame()
        progress_layout = QVBoxLayout(progress_frame)

        progress_title = QLabel(ui_text('📊 轉檔進度'))
        progress_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        progress_layout.addWidget(progress_title)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)

        layout.addWidget(progress_frame)

        # 輸出按鈕
        self.export_btn = QPushButton(ui_text('💾 輸出影片'))
        self.export_btn.clicked.connect(self.export_video)
        self.export_btn.setMinimumHeight(50)
        layout.addWidget(self.export_btn)

        # 狀態
        self.status_label = QLabel(ui_text('準備就緒'))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-size: 12px;")
        layout.addWidget(self.status_label)

        layout.addStretch()

    def refresh_plan(self):
        each=self.duration_spinbox.value()
        total=self.total_duration_spinbox.value()
        whole,part=divmod(total,each)
        label=ui_text('{} 段 × {} 秒').format(f'{whole}', f'{each}')
        if part: label+=ui_text(' ＋ 最後一張 {} 秒').format(f'{part}')
        self.plan.setText(ui_text('{}\u3000｜\u3000共 {} 秒 · {} 幀').format(f'{label}', f'{total}', f'{total * 24}'))

    @staticmethod
    def prepare_image(path, size, cover):
        with Image.open(path) as raw:
            img = ImageOps.exif_transpose(raw).convert('RGBA')
        img = (ImageOps.fit if cover else ImageOps.contain)(img,size,method=Image.Resampling.LANCZOS)
        canvas = Image.new('RGB', size, 'black')
        canvas.paste(img,((size[0]-img.width)//2,(size[1]-img.height)//2),img.getchannel('A'))
        return canvas

    def add_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, ui_text('選擇圖片檔案'), "",
            ui_text('圖片檔案 (*.jpg *.jpeg *.png *.bmp *.gif);;所有檔案 (*.*)')
        )

        if files:
            for file in files:
                abs_path = os.path.abspath(file)
                if abs_path not in self.image_files:
                    self.image_files.append(abs_path)
                    self.image_listbox.addItem(os.path.basename(file))

            self.status_label.setText(ui_text('已新增 {} 張圖片').format(f'{len(files)}'))

    def remove_selected_image(self):
        current_row = self.image_listbox.currentRow()
        if current_row >= 0:
            self.image_listbox.takeItem(current_row)
            del self.image_files[current_row]
            self.status_label.setText(ui_text('已移除圖片'))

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
            self.status_label.setText(ui_text('已上移圖片'))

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
            self.status_label.setText(ui_text('已下移圖片'))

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
            self.status_label.setText(ui_text('已反轉圖片順序'))

    def clear_images(self):
        self.image_files = []
        self.image_listbox.clear()
        self.status_label.setText(ui_text('已清空所有圖片'))

    def export_video(self):
        if not self.image_files:
            QMessageBox.critical(self, ui_text('錯誤'), ui_text('請先選擇圖片檔案'))
            return

        filename, _ = QFileDialog.getSaveFileName(
            self, ui_text('儲存影片'), "", ui_text('MP4檔案 (*.mp4);;所有檔案 (*.*)')
        )

        if not filename: return
        size = {'16:9':(1920,1080),'9:16':(1080,1920),'1:1':(1080,1080),
                '4:3':(1440,1080),'21:9':(2560,1080)}.get(('16:9','9:16','1:1','4:3','21:9',None)[self.ratio_combo.currentIndex()])
        args=(tuple(self.image_files),self.duration_spinbox.value(),self.total_duration_spinbox.value(),
              size,self.fit_combo.currentIndex() == 1,filename,self.encoder.currentIndex())
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0,0)
        self.export_btn.setEnabled(False)
        self.signals.status.emit(ui_text('正在製作影片…'))
        threading.Thread(target=self._export_worker,args=args,daemon=True).start()

    def closeEvent(self,event):
        if not self.export_btn.isEnabled():
            event.ignore()
        else:
            event.accept()

    def _export_worker(self,*args):
        try:
            engine=self.render(*args)
            self.signals.status.emit(ui_text('已輸出影片 · ')+engine)
            self.signals.finished.emit()
        except Exception as e:
            self.signals.status.emit(ui_text('輸出失敗'))
            self.signals.error.emit(str(e))

    @staticmethod
    def render(paths,each,total,size,cover,output,mode=0):
        if not paths or min(each,total)<1:
            raise ValueError(ui_text('請加入圖片並設定正秒數'))
        if size is None:
            with Image.open(paths[0]) as im:
                size=ImageOps.exif_transpose(im).size
        size=tuple(v+v%2 for v in size)
        with mp4_output(output) as tmp, tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            slots=(total+each-1)//each
            # Cache each source once. A duplicate end marker flushes the final hold.
            for i in range(slots+1):
                idx=min(i,slots-1)%len(paths)
                target=root/f'img_{i:06}.jpg'
                if idx==i:
                    im=SimpleVideoCreator.prepare_image(paths[idx],size,cover)
                    im.save(target,quality=96,subsampling=0)
                else:
                    original=root/f'img_{idx:06}.jpg'
                    try: os.link(original,target)
                    except OSError: shutil.copyfile(original,target)
            return transcode(['-framerate',f'1/{each}','-i',root/'img_%06d.jpg','-vf','fps=24',
                    '-frames:v',str(24*total)],tmp,mode)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    from jc_font import install_font
    install_font(app)
    window = SimpleVideoCreator()
    if len(sys.argv)>1:
        window.image_files.extend(sys.argv[1:])
        window.refresh_image_list()
    window.show()
    sys.exit(app.exec())
