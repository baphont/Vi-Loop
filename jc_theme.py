"""JC.WAAKU • Qt 6 footer and application colours. No network activity at startup."""
import os, re
from jc_i18n import tr
from PySide6.QtCore import Qt, QSettings, QUrl, QSize
from PySide6.QtGui import QIcon,QPixmap,QPainter,QDesktopServices,QPalette,QColor
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QWidget,QFrame,QLabel,QHBoxLayout,QRadioButton,
    QButtonGroup,QPushButton,QAbstractButton,QAbstractSpinBox,QComboBox,QLineEdit)
LINK = "https://link.jc-factory.net/"
LOGOS = ['<svg xmlns="http://www.w3.org/2000/svg" width="2529" height="384" role="img" viewBox="0 0 2529 384"><title>JC.WAAKU 焙茶反白橫標</title><g transform="translate(45 36) scale(3)"><path fill="#FFF3DC" fill-rule="evenodd" d="M0 73L25 63Q26 80 40 80Q52 80 52 63V28L21 30L7 7Q45 8 79 1V13Q90 0 113 0C139 0 156 14 160 36L134 43Q130 23 113 23C97 23 87 34 87 52C87 70 97 81 113 81Q131 81 135 61L161 68C156 92 139 104 112 104Q84 104 70 86Q61 104 37 104Q6 104 0 73Z"/><g transform="translate(213 52) scale(0.84)"><g transform="rotate(0)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(45)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(90)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(135)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(180)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(225)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(270)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(315)"><path fill="#FFA14E" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g></g><path transform="translate(260 0)" fill="#FFF3DC" fill-rule="evenodd" d="M0 3H29L44 65L61 3H84L101 65L117 3H145L116 101H88L72 46L56 101H28Z"/><path transform="translate(395 0)" fill="#FFF3DC" fill-rule="evenodd" d="M0 101L37 3H71L108 101H78L72 82H35L29 101ZM42 60H65L54 25Z"/><path transform="translate(505 0)" fill="#FFF3DC" fill-rule="evenodd" d="M0 101L37 3H71L108 101H78L72 82H35L29 101ZM42 60H65L54 25Z"/><path transform="translate(617 0)" fill="#FFF3DC" fill-rule="evenodd" d="M0 3H28V42L61 3H95L57 48L98 101H63L38 67L28 78V101H0Z"/><path transform="translate(716 0)" fill="#FFF3DC" fill-rule="evenodd" d="M0 3H28V61Q28 81 48.5 81Q69 81 69 61V3H97V60C97 91 78 104 48.5 104S0 91 0 60Z"/></g></svg>', '<svg xmlns="http://www.w3.org/2000/svg" width="2529" height="384" role="img" viewBox="0 0 2529 384"><title>JC.WAAKU 焙茶橫標</title><g transform="translate(45 36) scale(3)"><path fill="#48281D" fill-rule="evenodd" d="M0 73L25 63Q26 80 40 80Q52 80 52 63V28L21 30L7 7Q45 8 79 1V13Q90 0 113 0C139 0 156 14 160 36L134 43Q130 23 113 23C97 23 87 34 87 52C87 70 97 81 113 81Q131 81 135 61L161 68C156 92 139 104 112 104Q84 104 70 86Q61 104 37 104Q6 104 0 73Z"/><g transform="translate(213 52) scale(0.84)"><g transform="rotate(0)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(45)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(90)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(135)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(180)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(225)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(270)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g><g transform="rotate(315)"><path fill="#E85A26" fill-rule="evenodd" d="M-6 0L-8 -45L8 -50L6 0Z"/></g></g><path transform="translate(260 0)" fill="#48281D" fill-rule="evenodd" d="M0 3H29L44 65L61 3H84L101 65L117 3H145L116 101H88L72 46L56 101H28Z"/><path transform="translate(395 0)" fill="#48281D" fill-rule="evenodd" d="M0 101L37 3H71L108 101H78L72 82H35L29 101ZM42 60H65L54 25Z"/><path transform="translate(505 0)" fill="#48281D" fill-rule="evenodd" d="M0 101L37 3H71L108 101H78L72 82H35L29 101ZM42 60H65L54 25Z"/><path transform="translate(617 0)" fill="#48281D" fill-rule="evenodd" d="M0 3H28V42L61 3H95L57 48L98 101H63L38 67L28 78V101H0Z"/><path transform="translate(716 0)" fill="#48281D" fill-rule="evenodd" d="M0 3H28V61Q28 81 48.5 81Q69 81 69 61V3H97V60C97 91 78 104 48.5 104S0 91 0 60Z"/></g></svg>']
LIGHT= ("#FFF8EC","#FFFDF8","#F5E5D1","#CCB09A","#48281D","#765341","#A13911","#FFE0C7","#BA4317","#FFFFFF","#8A766A")

def _logo(light):
    data=LOGOS[int(light)].encode()
    renderer=QSvgRenderer(data)
    icon=QIcon()
    for ratio in (1,2,3):
        p=QPixmap(132*ratio,20*ratio)
        p.fill(Qt.transparent)
        painter=QPainter(p)
        renderer.render(painter)
        painter.end()
        p.setDevicePixelRatio(ratio)
        for mode in (QIcon.Normal,QIcon.Active,QIcon.Selected):
            icon.addPixmap(p,mode)
    return icon

from PySide6.QtCore import QEvent
from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtWidgets import QMenu

class _Rim(QWidget):
    """Keep the OS move/resize loop, including snapping on Windows."""
    def __init__(self, window, edges, cursor):
        super().__init__(window)
        self.edges=edges
        self.setCursor(cursor)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setAutoFillBackground(False)
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.window().windowHandle().startSystemResize(self.edges)
        else:
            super().mousePressEvent(e)

class _Drag(QWidget):
    def __init__(self,window,root,key):
        super().__init__(root)
        self.setObjectName("workTools")
        self.setFixedHeight(36)
        self.setToolTip(tr("拖曳移動 · 雙擊最大化或還原 · 右鍵開啟視窗選單","Drag to move · Double-click to maximize or restore · Right-click for window controls","ドラッグで移動 · ダブルクリックで最大化／元に戻す · 右クリックでメニュー"))
        self.rims=[]
        self.shortcut=QShortcut(QKeySequence("Alt+Space"),window)
        self.shortcut.activated.connect(lambda:self.menu(self.mapToGlobal(self.rect().bottomLeft())))
        l,r,t,b=Qt.LeftEdge,Qt.RightEdge,Qt.TopEdge,Qt.BottomEdge
        for flags,cursor in ((l,Qt.SizeHorCursor),(r,Qt.SizeHorCursor),(t,Qt.SizeVerCursor),(b,Qt.SizeVerCursor),
                             (l|t,Qt.SizeFDiagCursor),(r|b,Qt.SizeFDiagCursor),(r|t,Qt.SizeBDiagCursor),(l|b,Qt.SizeBDiagCursor)):
            self.rims.append(_Rim(window,flags,cursor))
        window.installEventFilter(self)
        self.sync(window)
    def sync(self,w):
        width,height=w.width(),w.height()
        for grip in self.rims:
            e=grip.edges
            horizontal=e & (Qt.LeftEdge|Qt.RightEdge)
            vertical=e & (Qt.TopEdge|Qt.BottomEdge)
            d=10 if horizontal and vertical else 5
            x=(0 if e & Qt.LeftEdge else width-d) if horizontal else 10
            y=(0 if e & Qt.TopEdge else height-d) if vertical else 10
            grip.setGeometry(x,y,d if horizontal else width-20,d if vertical else height-20)
            grip.setVisible(not (w.isMaximized() or w.isFullScreen()))
            grip.raise_()
    def eventFilter(self,obj,event):
        if event.type() in (QEvent.Resize,QEvent.WindowStateChange,QEvent.Show):
            self.sync(obj)
        return False
    def toggle(self):
        w=self.window()
        if w.isMaximized():w.showNormal()
        else:w.showMaximized()
    def menu(self,where):
        w=self.window()
        menu=QMenu(self)
        menu.addAction(tr("還原","Restore","元に戻す") if w.isMaximized() else tr("最大化","Maximize","最大化"),self.toggle)
        menu.addAction(tr("最小化","Minimize","最小化"),w.showMinimized)
        menu.addSeparator()
        menu.addAction(tr("關閉","Close","閉じる")+"\tAlt+F4",w.close)
        menu.exec(where)
        menu.deleteLater()
    def contextMenuEvent(self,e):
        self.menu(e.globalPos())
    def mouseDoubleClickEvent(self,e):
        if e.button()==Qt.LeftButton:self.toggle()
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:self.window().windowHandle().startSystemMove()
        else:super().mousePressEvent(e)

def _frame(window,root,key):
    window.setWindowFlag(Qt.FramelessWindowHint,True)
    layout=root.layout()
    margins=layout.contentsMargins()
    strip=_Drag(window,root,key)
    window.workDrag=strip
    line=QHBoxLayout(strip)
    line.setContentsMargins(4,0,0,0)
    first=layout.itemAt(0)
    if key=="JCW-STL":
        header=layout.takeAt(0).layout()
        for i in range(header.count()):
            label=header.itemAt(i).widget()
            if label:label.setAttribute(Qt.WA_TransparentForMouseEvents)
        line.addLayout(header,1)
    else:
        if first and first.layout() and first.layout().count()==2:
            url=first.layout().itemAt(1).widget()
            if isinstance(url,QLabel) and url.openExternalLinks() and url.isHidden():
                layout.takeAt(0).layout().deleteLater()
        title=QLabel(key,strip)
        title.setAttribute(Qt.WA_TransparentForMouseEvents)
        title.setObjectName("workName")
        line.addWidget(title)
        line.addStretch()
    x=QPushButton("×",strip)
    x.setObjectName("workClose")
    x.setAccessibleName(tr("關閉","Close","閉じる"))
    x.setToolTip(tr("關閉","Close","閉じる")+" (Alt+F4)")
    x.setFixedSize(40,32)
    x.setCursor(Qt.PointingHandCursor)
    x.setAutoDefault(False)
    x.clicked.connect(window.close)
    window.workClose=x
    line.addWidget(x)
    layout.setContentsMargins(max(6,margins.left()),6,max(6,margins.right()),margins.bottom())
    layout.insertWidget(0,strip)
    def paint(light):
        fg="#48281D" if light else "#F1F1F1"
        strip.setStyleSheet(f"""
          QWidget#workTools {{background:transparent;border:0;}}
          QLabel#workName {{background:transparent;color:{fg};padding:0;font-size:15px;font-weight:600;border:0;}}
          QPushButton#workClose {{background:transparent;color:{fg};border:1px solid transparent;border-radius:5px;padding:0;font:22px 'Segoe UI';}}
          QPushButton#workClose:hover,QPushButton#workClose:focus {{background:#B83232;color:white;}}
        """)
    return paint

def install(window, key):
    if hasattr(window,'teaBar'): return
    settings=QSettings('JC.WORK',key)
    root=window.centralWidget()
    for label in root.findChildren(QLabel):
        if label.openExternalLinks() and ('jc-factory.net/' in label.text() or 'linktr.ee' in label.text()):
            label.hide()
    # Preserve geometry, typography and semantic colours in per-control rules.
    local=[]
    for widget in root.findChildren(QWidget):
        if widget.styleSheet():
            local.append((widget,widget.styleSheet()))
    bar=QFrame(root);bar.setObjectName('teaBar')
    bar.setFixedHeight(44)
    row=QHBoxLayout(bar);row.setContentsMargins(13,2,13,2);row.setSpacing(14)
    group=QButtonGroup(bar);group.setExclusive(True)
    dark=QRadioButton(tr('深色','Dark','ダーク'),bar);light=QRadioButton(tr('淺色','Light','ライト'),bar)
    for i,b in enumerate((dark,light)):
        b.setObjectName(('teaDark','teaLight')[i])
        group.addButton(b,i);row.addWidget(b)
        b.setCursor(Qt.PointingHandCursor);b.setMinimumHeight(34)
    row.addStretch(1)
    brand=QPushButton(bar);brand.setObjectName('teaLink');brand.setFlat(True)
    brand.setAccessibleName('JC.WAAKU');brand.setToolTip(tr('JC.WAAKU 連結頁','JC.WAAKU links','JC.WAAKU リンク集'))
    brand.setCursor(Qt.PointingHandCursor);brand.setFixedSize(146,36)
    brand.setIconSize(QSize(132,20));brand.setAutoDefault(False)
    brand.clicked.connect(lambda checked=False:QDesktopServices.openUrl(QUrl(LINK)))
    row.addWidget(brand)
    root.layout().addWidget(bar)
    window.teaBar=bar;window.teaLight=light;window.teaDark=dark;window.teaLink=brand
    framePaint=_frame(window,root,key)
    original=window.styleSheet()
    window.nativeSheet=original
    # Only style the new footer in native mode. Do not override original widget styles.
    panel,accent=("#252526","#67C477")
    if key in ("Vi-Las","Vi-I2V") and "#161a1e" not in original:
        panel,accent="#101010","#FFFFFF"
    if "#161a1e" in original:
        panel,accent="#161a1e","#74DCAC"
    if key=="Vi-Vix Pro":
        panel,accent="#191919","#E1E1E1"
    native_footer=f"""
        QFrame#teaBar {{background:{panel};border:none;border-top:1px solid #46484A;}}
        QRadioButton#teaDark,QRadioButton#teaLight {{background:transparent;font-size:14px;color:#F1F1F1;spacing:6px;padding:0;}}
        QRadioButton::indicator {{width:14px;height:14px;border-radius:8px;border:1px solid #a0a4a9;background:{panel};}}
        QRadioButton::indicator:checked {{border:1px solid {accent};background:qradialgradient(cx:.5,cy:.5,radius:.5,fx:.5,fy:.5,stop:0 {accent},stop:.63 {accent},stop:.67 {panel},stop:1 {panel});}}
        QPushButton#teaLink {{padding:0;background:transparent;border:1px solid transparent;}}
        QPushButton#teaLink:hover,QPushButton#teaLink:focus,QRadioButton:focus {{border:1px solid {accent};}}
    """
    def recolor_badges(islight):
        for badge in root.findChildren(QLabel):
            paint=badge.styleSheet()
            for a,b in [('#ff797e','#AD2431'),('#81c88a','#23643B'),('#ffb465','#8D4500'),('#ffbd61','#8D4803')]:
                paint=paint.replace(a,b) if islight else paint.replace(b,a)
            if paint!=badge.styleSheet():badge.setStyleSheet(paint)
    def apply(islight):
        framePaint(islight)
        if not islight:
            if bar.property("mode")=="light":
                window.setStyleSheet(original)
                for w,style in local:
                    try:w.setStyleSheet(style)
                    except RuntimeError:pass
                recolor_badges(False)
            bar.setStyleSheet(native_footer)
            brand.setIcon(_logo(False))
            bar.setProperty('mode','dark')
            window.update()
            return
        bar.setStyleSheet("")
        bg,panel,box,line,fg,muted,accent,sel,action,on,disabled=LIGHT
        theme=f"""
        QMainWindow, QWidget, QWidget#root {{background:{bg};color:{fg};selection-background-color:{action};selection-color:{on};}}
        QFrame#teaBar {{background:{panel};border:none;border-top:1px solid {line};border-radius:0;}}
        QLabel,QCheckBox,QRadioButton {{background:transparent;color:{fg};border:0;}}
        QLabel#muted {{color:{muted};}}
        QLineEdit,QPlainTextEdit,QTextEdit,QAbstractSpinBox,QComboBox,QListView,QTreeView,QTableView,QMenu {{
          background:{panel};color:{fg};border:1px solid {line};border-radius:5px;padding:4px;}}
        QAbstractItemView::item:selected,QMenu::item:selected {{background:{sel};color:{fg};}}
        QPushButton,QToolButton {{background:{box};color:{fg};border:1px solid {line};border-radius:5px;padding:5px 9px;}}
        QPushButton:hover,QToolButton:hover,QPushButton:checked {{background:{sel};border-color:{accent};}}
        QPushButton[primary="true"],QPushButton#primary {{background:{action};color:{on};font-weight:bold;border:1px solid {action};}}
        QPushButton[primary="true"]:hover,QPushButton#primary:hover {{border:1px solid {fg};}}
        QProgressBar {{background:{panel};border:1px solid {line};color:{fg};text-align:center;}}
        QProgressBar::chunk,QSlider::sub-page:horizontal {{background:{accent};}}
        QSlider::groove:horizontal {{height:4px;background:{line};}}
        QSlider::handle:horizontal {{width:14px;margin:-5px 0;border-radius:7px;background:{action};}}
        QGroupBox {{border:1px solid {line};margin-top:12px;padding-top:8px;}}
        QGroupBox::title {{color:{muted};subcontrol-origin:margin;}}
        QPushButton:disabled,QPushButton[primary="true"]:disabled,QPushButton#primary:disabled,QToolButton:disabled,QComboBox:disabled,QLabel:disabled {{color:{disabled};background:{panel};border-color:{line};}}
        QRadioButton#teaDark,QRadioButton#teaLight {{font-size:14px;color:{fg};spacing:6px;padding:0;}}
        QRadioButton::indicator {{width:14px;height:14px;border-radius:8px;border:1px solid {muted};background:{panel};}}
        QRadioButton::indicator:checked {{border:1px solid {accent};background:qradialgradient(cx:.5,cy:.5,radius:.5,fx:.5,fy:.5, stop:0 {accent},stop:.63 {accent},stop:.67 {panel},stop:1 {panel});}}
        QPushButton#teaLink {{padding:0;background:transparent;border:1px solid transparent;}}
        QPushButton#teaLink:hover,QPushButton#teaLink:focus,QRadioButton:focus {{border:1px solid {accent};}}
        """
        # Keep structural selectors but remove the original app's hard-coded colours.
        def neutral(s):
            s=re.sub(r'(?i)(solid\s+)#[0-9a-f]{3,8}',lambda m:m[1]+line,s)
            return re.sub(r'(?i)(?<![-\w])(?:background(?:-color)?|color|selection-color|selection-background-color)\s*:[^;}]+;?', '',s)
        window.setStyleSheet(neutral(original)+theme)
        recolor_badges(True)
        for w,s in local:
            try:
                if isinstance(w,QAbstractButton):
                    clean=neutral(s)
                    if 'QPushButton' not in s and 'QToolButton' not in s and '{' not in s: clean=''
                else:
                    clean=neutral(s)
                    if isinstance(w,QFrame) and not isinstance(w,QLabel) and 'background' in s and '{' not in s:
                        clean+=';background-color:'+panel+';'
                w.setStyleSheet(clean)
            except RuntimeError:pass
        brand.setIcon(_logo(islight))
        bar.setProperty('mode','light' if islight else 'dark')
        window.update()
    def select(button):
        islight=button is light
        apply(islight)
        if not os.getenv('JC_UI_TEST'):
            settings.setValue('appearance',bar.property('mode'))
    group.buttonClicked.connect(select)
    useLight=settings.value('appearance','dark')=='light' and not os.getenv('JC_UI_TEST')
    (light if useLight else dark).setChecked(True)
    apply(useLight)
    if os.getenv("JC_UI_TEST")=="smoke":
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QApplication
        def ready():
            path=os.getenv('JC_UI_READY_FILE')
            if path:
                with open(path,'xb') as target:
                    target.write(b'ready')
        QTimer.singleShot(0,ready)
        def smoke():
            ok=bool(window.windowFlags() & Qt.FramelessWindowHint) and window.workClose.isVisible() and not brand.icon().isNull() and window.windowTitle().endswith("｜JC.WAAKU")
            for choice,mode in ((light,"light"),(dark,"dark")):
                choice.click()
                from jc_font import verify_font
                ok = verify_font(window, mode) and ok
                ok=ok and (mode!="dark" or window.styleSheet()==original) and choice.isChecked() and bar.property("mode")==mode and not brand.icon().isNull()
            QApplication.exit(0 if ok else 7)
        QTimer.singleShot(100,smoke)
