"""JC Display 0.84 artwork shared by the launcher, Qt windows and previews."""
from functools import lru_cache
from pathlib import Path
import zipfile
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap

BRAND_URL = 'https://link.jc-factory.net/'
ASSET = 'docs/jc-display.png'


@lru_cache(maxsize=1)
def image_bytes():
    folder = Path(__file__).parent
    if folder.is_file():
        with zipfile.ZipFile(folder) as archive:
            return archive.read(ASSET)
    return (folder / ASSET).read_bytes()


def brand_pixmap(size):
    image = QPixmap()
    if not image.loadFromData(image_bytes(), 'PNG'):
        raise RuntimeError('JC Display logo is unavailable')
    return image.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)


def brand_icon():
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 96, 128, 256):
        icon.addPixmap(brand_pixmap(size))
    return icon
