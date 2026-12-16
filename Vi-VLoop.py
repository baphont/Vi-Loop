import sys
import os
import re
import threading
import subprocess
import tempfile

import imageio_ffmpeg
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


def get_video_info(ffmpeg_path: str, video_path: str) -> tuple[float | None, bool]:
    """Return (duration_seconds, has_audio). Duration may be None if parse fails."""
    p = subprocess.run(
        [ffmpeg_path, "-hide_banner", "-i", video_path],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    out = (p.stdout or "") + "\n" + (p.stderr or "")
    dur = _parse_duration_from_ffmpeg_output(out)
    has_audio = "Audio:" in out
    return dur, has_audio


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
        self.setFixedSize(900, 520)
        self.setWindowTitle("Vi-Loop 1.0")
        from pathlib import Path
        from PySide6.QtGui import QIcon as BrandIcon
        self.setWindowIcon(BrandIcon(str(Path(__file__).resolve().parent / "docs" / "jc-display.png")))

        self.signals = WorkerSignals()
        self.signals.finished.connect(self.on_finished)
        self.signals.error.connect(self.on_error)
        self.signals.status.connect(self.on_status)

        self.input_video: str | None = None

        self.setup_ui()
        self.setup_dark_theme()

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
        url.setText('<a href="https://link.jc-factory.net/" style="color: #4CAF50; text-decoration: none; font-weight:bold;">https://link.jc-factory.net/</a>')
        url.setAlignment(Qt.AlignmentFlag.AlignRight)
        url_layout.addWidget(url)
        layout.addLayout(url_layout)

        # Input
        in_frame = QFrame()
        in_l = QVBoxLayout(in_frame)

        in_title = QLabel("📼 輸入影片")
        in_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        in_l.addWidget(in_title)

        row = QHBoxLayout()
        self.input_label = QLabel("尚未選擇影片")
        self.input_label.setStyleSheet("color: #AAAAAA;")
        row.addWidget(self.input_label)

        pick_btn = QPushButton("📁 選擇影片")
        pick_btn.clicked.connect(self.pick_video)
        row.addWidget(pick_btn)
        in_l.addLayout(row)

        layout.addWidget(in_frame)

        # Settings
        s_frame = QFrame()
        s_l = QVBoxLayout(s_frame)

        s_title = QLabel("⚙️ 設置")
        s_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        s_l.addWidget(s_title)

        total_row = QHBoxLayout()
        total_row.addWidget(QLabel("輸出總時長:"))
        self.total_spin = QSpinBox()
        self.total_spin.setRange(1, 24 * 3600)
        self.total_spin.setValue(12 * 60)
        self.total_spin.setSuffix(" 秒")
        total_row.addWidget(self.total_spin)
        total_row.addStretch()
        s_l.addLayout(total_row)

        layout.addWidget(s_frame)

        # Progress
        p_frame = QFrame()
        p_l = QVBoxLayout(p_frame)
        p_title = QLabel("📊 轉檔進度")
        p_title.setFont(QFont("Microsoft JhengHei", 12, QFont.Weight.Bold))
        p_l.addWidget(p_title)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setRange(0, 0)  # indeterminate
        p_l.addWidget(self.progress)

        layout.addWidget(p_frame)

        # Export
        self.export_btn = QPushButton("💾 輸出 Loop 影片")
        self.export_btn.setMinimumHeight(42)
        self.export_btn.clicked.connect(self.export)
        layout.addWidget(self.export_btn)

        self.status_label = QLabel("準備就緒")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-size: 12px;")
        layout.addWidget(self.status_label)

        layout.addStretch()

    def pick_video(self):
        f, _ = QFileDialog.getOpenFileName(
            self,
            "選擇影片",
            "",
            "Video Files (*.mp4 *.mov *.mkv *.avi *.webm);;All Files (*.*)"
        )
        if not f:
            return
        self.input_video = os.path.abspath(f)
        self.input_label.setText(os.path.basename(self.input_video))
        self.status_label.setText("已選擇影片")

    def export(self):
        if not self.input_video:
            QMessageBox.critical(self, "錯誤", "請先選擇影片")
            return

        out, _ = QFileDialog.getSaveFileName(self, "儲存影片", "", "MP4檔案 (*.mp4);;所有檔案 (*.*)")
        if not out:
            return

        self.progress.setVisible(True)
        self.export_btn.setEnabled(False)
        threading.Thread(target=self._worker, args=(out,), daemon=True).start()

    def _worker(self, output_file: str):
        try:
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            if not ffmpeg_path:
                raise Exception("找不到 FFmpeg")

            target_total = int(self.total_spin.value())
            if target_total <= 0:
                raise Exception("總時長必須 > 0")

            duration, has_audio = get_video_info(ffmpeg_path, self.input_video)
            if not duration or duration <= 0:
                raise Exception("無法讀取影片時長")

            # Choose loop count close to target. Ensure at least 1.
            loops = max(1, int(round(target_total / duration)))
            # Avoid extreme speed by nudging loops if necessary.
            # speed_factor = (loops*duration) / target_total
            def speed_for(n: int) -> float:
                return (n * duration) / target_total

            best_loops = loops
            best_err = abs((loops * duration) - target_total)
            for cand in [loops - 2, loops - 1, loops, loops + 1, loops + 2]:
                if cand < 1:
                    continue
                err = abs((cand * duration) - target_total)
                if err < best_err:
                    best_err = err
                    best_loops = cand
            loops = best_loops

            speed = speed_for(loops)

            self.signals.status.emit(
                f"原片: {duration:.2f}s  目標: {target_total}s  loop: {loops} 次  倍速: {speed:.4f}x"
            )

            # Build concat list
            with tempfile.TemporaryDirectory() as td:
                list_path = os.path.join(td, "concat.txt")
                # concat demuxer requires escaping single quotes; easiest: replace with '\''
                safe_path = self.input_video.replace("'", "'\\''")
                with open(list_path, "w", encoding="utf-8") as f:
                    for _ in range(loops):
                        f.write(f"file '{safe_path}'\n")

                # setpts: output_pts = input_pts / speed
                # atempo: same speed factor
                vf = f"setpts=PTS/{speed:.6f},scale=ceil(iw/2)*2:ceil(ih/2)*2"

                cmd = [
                    ffmpeg_path,
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    list_path,
                ]

                if has_audio:
                    atempo = build_atempo_chain(speed)
                    filter_complex = f"[0:v]{vf}[v];[0:a]{atempo}[a]"
                    cmd += [
                        "-filter_complex",
                        filter_complex,
                        "-map",
                        "[v]",
                        "-map",
                        "[a]",
                        "-c:v",
                        "libx264",
                        "-preset",
                        "medium",
                        "-crf",
                        "23",
                        "-pix_fmt",
                        "yuv420p",
                        "-c:a",
                        "aac",
                        "-b:a",
                        "192k",
                        "-movflags",
                        "+faststart",
                        output_file,
                    ]
                else:
                    cmd += [
                        "-vf",
                        vf,
                        "-c:v",
                        "libx264",
                        "-preset",
                        "medium",
                        "-crf",
                        "23",
                        "-pix_fmt",
                        "yuv420p",
                        "-movflags",
                        "+faststart",
                        output_file,
                    ]

                p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
                if p.returncode != 0:
                    err = (p.stderr or p.stdout or "").strip()
                    raise Exception(err or "ffmpeg 轉檔失敗")

            self.signals.finished.emit(output_file)

        except Exception as e:
            self.signals.error.emit(str(e))

    def on_finished(self, output_file: str):
        self.progress.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.information(self, "成功", f"輸出完成！\n{output_file}")

    def on_error(self, msg: str):
        self.progress.setVisible(False)
        self.export_btn.setEnabled(True)
        QMessageBox.critical(self, "錯誤", msg)

    def on_status(self, msg: str):
        self.status_label.setText(msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = ViVLoop()
    w.show()
    sys.exit(app.exec())
