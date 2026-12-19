"""Load the bundled typeface only in this application, before constructing widgets."""
from pathlib import Path
from PySide6.QtGui import QFontDatabase, QFont, QFontInfo

def install_font(app):
    path = Path(__file__).resolve().parent / "fonts" / "WAAKUFold-SemiBold.ttf"
    handle = QFontDatabase.addApplicationFont(str(path))
    families = QFontDatabase.applicationFontFamilies(handle)
    if not families:
        return
    face = app.font()
    face.setFamilies([families[0], "Microsoft JhengHei UI", "Yu Gothic UI", "Segoe UI"])
    face.setWeight(QFont.Weight.DemiBold)
    app.setFont(face)
    app.setProperty("jcFamily", families[0])

def verify_font(window, mode):
    import os
    from PySide6.QtWidgets import QApplication, QLabel, QAbstractButton, QLineEdit, QComboBox
    from PySide6.QtCore import QObject
    app = QApplication.instance()
    app.processEvents()
    family = app.property("jcFamily")
    controls = [w for w in window.findChildren(QObject)
                if isinstance(w, (QLabel, QAbstractButton, QLineEdit, QComboBox)) and w.isVisible()]
    wrong = [w.objectName() or type(w).__name__ for w in controls if QFontInfo(w.font()).family()!=family]
    target = os.environ.get("JC_FONT_PROOF")
    if target:
        import json
        p = Path(target)
        window.grab().save(str(p / (mode+".png")))
        (p / (mode+".json")).write_text(json.dumps(dict(family=family,controls=len(controls),wrong=wrong),ensure_ascii=False),encoding="utf-8")
    return bool(controls and family in ("WAAKU Fold","WAAKU 方折體","WAAKU Fold SemiBold","WAAKU 方折體 SemiBold") and not wrong)

