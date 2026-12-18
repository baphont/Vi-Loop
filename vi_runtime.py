"""FFmpeg encoding and interface utilities for Vi-Loop."""
from jc_i18n import msg as ui_text, tr
import os
from jc_brand import BRAND_URL, brand_icon, brand_pixmap
from pathlib import Path
import shutil
import subprocess
import tempfile
from contextlib import contextmanager


def ffmpeg():
    exe = os.getenv('VI_FFMPEG')
    if exe and Path(exe).is_file():
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        pass
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    raise RuntimeError(ui_text('找不到 FFmpeg，請將 VI_FFMPEG 設為執行檔的完整路徑。'))


def process(args):
    return subprocess.run([ffmpeg(), '-nostdin', '-hide_banner'] + list(map(str,args)),
                          stdin=subprocess.DEVNULL, capture_output=True, encoding='utf8',
                          errors='replace', creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))


def options():
    from PySide6.QtWidgets import QComboBox
    combo = QComboBox()
    combo.addItems([ui_text('自動 · 優先 NVIDIA，失敗改 CPU'), 'CPU · H.264', 'NVIDIA · NVENC'])
    combo.setToolTip(ui_text('自動會先試編 3 幀。選擇 NVIDIA 時若無法使用，將直接回報原因。'))
    return combo


def transcode(args, output, mode=0):
    nv = ['-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','24','-b:v','0']
    cpu = ['-c:v','libx264','-preset','veryfast','-crf','19']
    if mode == 0:
        try:
            probe = process(['-v','error','-f','lavfi','-i','color=s=384x256:r=24',
                             '-frames:v','3'] + nv + ['-f','null','-'])
            mode = 1 if probe.returncode else 0
        except OSError:
            mode = 1
    pixel = ['-pix_fmt','yuv420p']
    if mode != 1:
        try:
            encode(args + nv + pixel,output)
            return 'NVENC'
        except RuntimeError:
            if mode == 2:
                raise
            # output is a private scratch file inside mp4_output, never the user's target.
            if Path(output).exists():
                Path(output).rename(Path(output).with_suffix('.failed'))
    encode(args + cpu + pixel,output)
    return 'CPU'


def encode(args, output):
    r = process(['-v','error','-n'] + args + ['-movflags','+faststart',output])
    if r.returncode or not Path(output).is_file():
        raise RuntimeError(r.stderr.strip()[-500:] or ui_text('影片編碼失敗'))


@contextmanager
def mp4_output(path):
    dest = Path(path)
    if dest.suffix.lower() != '.mp4':
        dest = Path(str(dest)+'.mp4')
    if dest.exists():
        raise FileExistsError(ui_text('為保護原檔，請改用未使用的檔名。'))
    with tempfile.TemporaryDirectory(dir=dest.parent) as directory:
        tmp = Path(directory)/'render.mp4'
        yield tmp
        if not tmp.is_file() or tmp.stat().st_size < 50:
            raise RuntimeError(ui_text('未產生有效成品'))
        if dest.exists():
            raise FileExistsError(ui_text('同名檔案已存在'))
        tmp.rename(dest)

def finish_window(window, primary, label):
    """Shared controls for both Vi-Loop windows."""
    from PySide6.QtWidgets import QLabel, QPushButton
    from PySide6.QtCore import Qt
    import re
    from PySide6.QtCore import QBuffer, QIODevice
    import base64
    window.setWindowIcon(brand_icon())
    buffer = QBuffer()
    buffer.open(QIODevice.WriteOnly)
    brand_pixmap(64).save(buffer, 'PNG')
    logo = base64.b64encode(buffer.data()).decode('ascii')
    primary.setProperty('primary',True)
    for obj in window.findChildren(QPushButton)+window.findChildren(QLabel):
        if isinstance(obj,QLabel) and obj.openExternalLinks():
            obj.setMinimumHeight(36)
            obj.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            obj.setText(f'<img src="data:image/png;base64,{logo}" width="32" height="32" valign="middle"/>'
                        f'　<span style="font-weight:700;color:#ecf5f1">{label}</span>'
                        f'　 ·　<a href="{BRAND_URL}" style="text-decoration:none;color:#74DCAC">JC.WAAKU ↗</a>')
            continue
        text=re.sub(r'^[\U00010000-\U0010ffff\u2600-\u27ff\ufe0f\u2b00-\u2bff]+\s*','',obj.text())
        if text!=obj.text(): obj.setText(text)
    window.setStyleSheet(window.styleSheet()+"""
        QWidget {background-color:#161a1e; color:#e5eaef; font-family:'Microsoft JhengHei UI','Microsoft JhengHei','Segoe UI';}
        QPushButton, QLineEdit, QComboBox, QSpinBox {background:#252c33; border:1px solid #404950;
            color:#eff4f7; border-radius:5px; font-size:13px; min-height:21px; padding:4px 9px;}
        QPushButton:hover {background:#34414b; border-color:#8397a4}
        QPushButton:disabled {background:#20262c;color:#85939d}
        QPushButton[primary="true"]:enabled {background:#177749;border:1px solid #299760;color:white;font-weight:700}
        QPushButton[primary="true"]:hover {background:#218853;}
        QListWidget {background:#0f1418; border:1px solid #39454c; border-radius:7px; padding:5px}
        QListWidget::item:selected {background:#226e49; color:#fffeff}
        QProgressBar {background:#0e1215;border:1px solid #3c464d; border-radius:4px;min-height:9px}
        QProgressBar::chunk {background:#52c58f}
        QComboBox QAbstractItemView {color:#e5eaf1; background:#222932; selection-background-color:#176849}
    """)
