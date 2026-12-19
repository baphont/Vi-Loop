from jc_i18n import msg as ui_text, tr
import sys
import os
import re
import threading

from vi_runtime import options, mp4_output, transcode, process, encode
from pathlib import Path
from PySide6.QtWidgets import QComboBox
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QFrame,
    QHBoxLayout, QVBoxLayout,
    QPushButton, QFileDialog, QSpinBox, QMessageBox, QProgressBar, QStyle
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt, Signal, QObject


class WorkerSignals(QObject):
    finished = Signal(str)
    error = Signal(str)
    status = Signal(str)


def _parse_duration_from_ffmpeg_output(text: str) -> float | None:
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    if not m:
        return None
    h = int(m.group(1))
    mi = int(m.group(2))
    s = float(m.group(3))
    return h * 3600 + mi * 60 + s


def get_video_info(path):
    result=process(['-i',path])
    text=result.stderr
    dur=_parse_duration_from_ffmpeg_output(text)
    if not dur or 'Video:' not in text or dur<=0:
        raise ValueError(ui_text('無法辨識影片或片長'))
    has_audio='Audio:' in text
    compatible='Video: h264' in text and ('Audio: aac' in text or not has_audio)
    match=re.search(r'Video:[^\n]*?([0-9.]+) fps',text)
    fps=float(match.group(1)) if match else 0.
    if fps<=0:
        raise ValueError(ui_text('無法讀取影片幀率'))
    standard={23.98:24000/1001,29.97:30000/1001,59.94:60000/1001}
    fps=standard.get(fps,fps)
    # Remove hundredth-second container rounding for standard short CFR clips.
    aligned=round(dur*fps)/fps
    if aligned>0 and abs(aligned-dur)<.006:
        dur=aligned
    return dur,has_audio,compatible,fps


def plan(duration, target, native=False):
    if duration <= 0: raise ValueError(ui_text('無效片長'))
    if target<=0: raise ValueError(ui_text('請指定正秒數'))
    count=max(1,round(target/duration))
    speed=1 if native or abs(duration*count-target)<1e-5 else count*duration/target
    return count, speed, count*duration/speed


def render(source, output, target, native=False, mode=0):
    duration,audio,compatible,fps = get_video_info(source)
    count,speed,_=plan(duration,target,native)
    # Mapping video separately avoids accumulating AAC priming samples at each join.
    args=['-stream_loop',str(count-1),'-i',source]
    audio_args=[]
    if audio and count>1:
        samples=round(duration*48000)
        args+=['-i',source,'-map','0:v:0','-map','1:a:0']
        filters=(f'aresample=48000,apad=whole_len={samples},atrim=end_sample={samples},'
                 f'aloop=loop={count-1}:size={samples},asetpts=N/SR/TB')
        if speed!=1: filters+=','+build_atempo_chain(speed)
        length=round(count*samples/speed)
        filters+=f',apad=whole_len={length},atrim=end_sample={length}'
        audio_args=['-af',filters,'-c:a','aac','-b:a','192k']
    else:
        args+=['-map','0:v:0','-map','0:a:0?']
        if audio:
            audio_args=['-af',build_atempo_chain(speed),'-c:a','aac','-b:a','192k']
    with mp4_output(output) as tmp:
        if compatible and speed==1:
            try:
                if audio and count>1:
                    encode(args+['-c:v','copy']+audio_args,tmp)
                    return ui_text('影像直拷 · 音軌重新對齊')
                encode(args+['-c','copy'],tmp)
                return ui_text('原速直拷 · 影音未重編')
            except RuntimeError:
                if tmp.exists():
                    tmp.rename(tmp.with_suffix('.remux-failed'))
        vf=f'settb=AVTB,setpts=(PTS-STARTPTS)/{speed:.10f},pad=ceil(iw/2)*2:ceil(ih/2)*2'
        frames=max(1,round(count*duration*fps/speed))
        vf+=f',fps={fps:.9f},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={frames}'
        args+=['-vf',vf,'-r',f'{fps:.9f}','-fps_mode','cfr']
        return transcode(args+audio_args,tmp,mode)


def build_atempo_chain(speed: float) -> str:
    """ffmpeg atempo supports 0.5..2.0 per filter. Chain to reach speed."""
    if speed <= 0:
        raise ValueError("speed must be > 0")

    filters: list[float] = []
    s = speed

    while s > 2.0:
        filters.append(2.0)
        s /= 2.0

    while s < 0.5:
        filters.append(0.5)
        s /= 0.5

    filters.append(s)
    return ",".join([f"atempo={x:.6f}" for x in filters])


class ViVLoop(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(900,600)
        self.setWindowTitle("Vi-Loop｜JC.WAAKU")

        self.signals = WorkerSignals()
        self.signals.finished.connect(self.on_finished)
        self.signals.error.connect(self.on_error)
        self.signals.status.connect(self.on_status)

        self.input_video: str | None = None

        self.setup_ui()
        self.setup_dark_theme()
        from vi_runtime import finish_window
        finish_window(self,self.export_btn,ui_text('Vi-Loop\u3000影片循環'))
        from jc_theme import install
        install(self,"Vi-Loop")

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

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setSpacing(16)
        layout.setContentsMargins(30, 20, 30, 20)

        # Top right URL (same style as Vi-I2V)
        url_layout = QHBoxLayout()
        url_layout.addStretch()
        url = QLabel()
        url.setTextFormat(Qt.TextFormat.RichText)
        url.setOpenExternalLinks(True)
        url.setAlignment(Qt.AlignmentFlag.AlignRight)
        url_layout.addWidget(url)
        layout.addLayout(url_layout)

        # Input
        in_frame = QFrame()
        in_l = QVBoxLayout(in_frame)

        in_title = QLabel(ui_text('📼 輸入影片'))
        in_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        in_l.addWidget(in_title)

        row = QHBoxLayout()
        self.input_label = QLabel(ui_text('尚未選擇影片'))
        self.input_label.setStyleSheet("color: #AAAAAA;")
        row.addWidget(self.input_label)

        pick_btn = QPushButton(ui_text('📁 選擇影片'))
        pick_btn.clicked.connect(self.pick_video)
        row.addWidget(pick_btn)
        in_l.addLayout(row)

        layout.addWidget(in_frame)

        # Settings
        s_frame = QFrame()
        s_l = QVBoxLayout(s_frame)

        s_title = QLabel(ui_text('⚙️ 設置'))
        s_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        s_l.addWidget(s_title)

        total_row = QHBoxLayout()
        total_row.addWidget(QLabel(ui_text('輸出總時長:')))
        self.total_spin = QSpinBox()
        self.total_spin.setRange(1, 24 * 3600)
        self.total_spin.setValue(12 * 60)
        self.total_spin.setSuffix(ui_text(' 秒'))
        total_row.addWidget(self.total_spin)
        total_row.addStretch()
        s_l.addLayout(total_row)

        self.strategy=QComboBox()
        self.strategy.addItems([ui_text('貼近指定片長 · 微調倍速'),ui_text('原速完整循環 · 取最接近的整圈')])
        self.encoder=options()
        total_row.addWidget(self.strategy)
        s_l.addWidget(self.encoder)
        self.plan_label=QLabel(ui_text('H.264 搭配 AAC 或無聲時，原速優先複製畫面。'))
        self.plan_label.setStyleSheet('color:#75D694; font-weight:600; padding:6px')
        s_l.addWidget(self.plan_label)
        self.source_info=None
        self.strategy.currentIndexChanged.connect(self.update_plan)
        self.total_spin.valueChanged.connect(self.update_plan)
        layout.addWidget(s_frame)

        # Progress
        p_frame = QFrame()
        p_l = QVBoxLayout(p_frame)
        p_title = QLabel(ui_text('📊 轉檔進度'))
        p_title.setFont(QFont(QApplication.font().family(), 12, QFont.Weight.DemiBold))
        p_l.addWidget(p_title)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setRange(0, 0)  # indeterminate
        p_l.addWidget(self.progress)

        layout.addWidget(p_frame)

        # Export
        self.export_btn = QPushButton(ui_text('💾 輸出 Loop 影片'))
        self.export_btn.setMinimumHeight(42)
        self.export_btn.clicked.connect(self.export)
        layout.addWidget(self.export_btn)

        self.status_label = QLabel(ui_text('準備就緒'))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-size: 12px;")
        layout.addWidget(self.status_label)

        layout.addStretch()

    def pick_video(self):
        f, _ = QFileDialog.getOpenFileName(
            self,
            ui_text('選擇影片'),
            "",
            tr('影片','Videos','動画') + ' (*.mp4 *.mov *.mkv *.avi *.webm);;' + tr('所有檔案','All files','すべてのファイル') + ' (*.*)'
        )
        if not f:
            return
        self.load_source(f)

    def load_source(self,f):
        try:
            self.source_info=get_video_info(f)
        except Exception as exc:
            self.input_video=None
            self.source_info=None
            self.input_label.setText(ui_text('尚未選擇影片'))
            self.status_label.setText(str(exc))
            self.plan_label.setText(ui_text('請重新選擇影片'))
            return
        self.input_video = os.path.abspath(f)
        self.update_plan()
        self.input_label.setText(os.path.basename(self.input_video))
        self.status_label.setText(ui_text('已選擇影片'))

    def update_plan(self):
        if not self.source_info: return
        duration,_,ok,_=self.source_info
        count,speed,out=plan(duration,self.total_spin.value(),self.strategy.currentIndex()==1)
        direct=ok and speed==1
        self.encoder.setEnabled(not direct)
        method=(ui_text('畫面直拷 · 音軌對齊') if self.source_info[1] and count>1 else ui_text('優先直拷')) if direct else ui_text('重新編碼')
        self.plan_label.setText(ui_text('原片 {} 秒   ×   {} 圈    ｜    {} 倍速    ｜    預計 {} 秒   ·   {}').format(f'{duration:.2f}', f'{count}', f'{speed:.4f}', f'{out:.2f}', f'{method}'))

    def closeEvent(self,event):
        if not self.export_btn.isEnabled():
            event.ignore()
        else:
            event.accept()

    def export(self):
        if not self.input_video:
            QMessageBox.critical(self, ui_text('錯誤'), ui_text('請先選擇影片'))
            return

        out, _ = QFileDialog.getSaveFileName(self, ui_text('儲存影片'), "", ui_text('MP4檔案 (*.mp4);;所有檔案 (*.*)'))
        if not out:
            return

        self.progress.setVisible(True)
        self.export_btn.setEnabled(False)
        if not out.lower().endswith('.mp4'):out+='.mp4'
        args=(self.input_video,out,self.total_spin.value(),self.strategy.currentIndex()==1,self.encoder.currentIndex())
        self.status_label.setText(ui_text('處理中…'))
        threading.Thread(target=self._worker,args=args,daemon=True).start()

    def _worker(self,src,out,total,native,mode):
        try:
            engine=render(src,out,total,native,mode)
            self.signals.status.emit(ui_text('已完成 · {}').format(f'{engine}'))
            self.signals.finished.emit(out)
        except Exception as e:
            self.signals.status.emit(ui_text('無法輸出'))
            self.signals.error.emit(str(e))

    def on_finished(self, output_file: str):
        self.progress.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.information(self, ui_text('成功'), ui_text('輸出完成！\n{}').format(f'{output_file}'))

    def on_error(self, msg: str):
        self.progress.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.critical(self, ui_text('錯誤'), msg)

    def on_status(self, msg: str):
        self.status_label.setText(msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    from jc_font import install_font
    install_font(app)
    w = ViVLoop()
    if len(sys.argv)>1: w.load_source(sys.argv[1])
    w.show()
    sys.exit(app.exec())
