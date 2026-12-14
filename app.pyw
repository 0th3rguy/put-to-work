# -*- coding: utf-8 -*-
"""app.pyw — 「放入工作目录」主界面（Qt 6 / PySide6）。

用法
  资源管理器选中文件 → 右键 → 放入工作目录        （也可直接把文件拖到窗口上）
  → 输入中文 / 拼音首字母 / 全拼 → ↑↓ 选 → 回车
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtCore import (  # noqa: E402
    QAbstractListModel, QEasingCurve, QModelIndex, QPropertyAnimation, QRectF,
    QSize, Qt, QTimer, Signal,
)
from PySide6.QtGui import (  # noqa: E402
    QBrush, QColor, QFont, QFontMetrics, QGuiApplication, QIcon, QPainter,
    QPainterPath, QPen, QPixmap,
)
from PySide6.QtNetwork import QLocalServer, QLocalSocket  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QAbstractItemView, QApplication, QHBoxLayout, QLabel, QLineEdit, QListView,
    QPushButton, QStyle, QStyledItemDelegate, QVBoxLayout, QWidget,
)

import core  # noqa: E402
import i18n  # noqa: E402
from i18n import t  # noqa: E402

APPDIR = core.APPDIR
ASSETS = core.ASSETS
PIPE = "PutToWork.single.instance"

# ------------------------------------------------------------------ 配色
BG = "#ffffff"
CARD = "#f4f6f8"
BORDER = "#e4e7eb"
TEXT = "#17191d"
SUBTLE = "#8a9099"
FAINT = "#b3b9c1"
ACCENT = "#2f6fed"
ACCENT_DARK = "#2557c9"
OK = "#12915a"
ERR = "#d93a2b"

ROW_H = 56
PAD = 20


def fnt(px, weight=QFont.Weight.Normal, family=None):
    f = QFont(family or i18n.font_family())
    f.setPixelSize(px)
    f.setWeight(weight)
    f.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    return f


def folder_path(r: QRectF, color: QColor):
    """矢量文件夹，比 emoji/位图更贴合文字基线。"""
    p = QPainterPath()
    w, h = r.width(), r.height()
    p.addRoundedRect(QRectF(r.left(), r.top() + h * 0.10,
                            w * 0.44, h * 0.26), 1.8, 1.8)
    p.addRoundedRect(QRectF(r.left(), r.top() + h * 0.26,
                            w, h * 0.68), 2.6, 2.6)
    del color
    return p


def magnifier_path(r: QRectF):
    p = QPainterPath()
    cx, cy = r.center().x(), r.center().y()
    rad = r.width() * 0.32
    p.addEllipse(QRectF(cx - rad, cy - rad, rad * 2, rad * 2))
    p.moveTo(cx + rad * 0.72, cy + rad * 0.72)
    p.lineTo(cx + rad * 1.45, cy + rad * 1.45)
    return p


class DirDelegate(QStyledItemDelegate):
    CHEV_W = 26

    def sizeHint(self, option, index):  # noqa: N802
        return QSize(10, ROW_H)

    @classmethod
    def chevron_rect(cls, rect):
        """行尾「›」的点击区（与 paint 里画的位置一致）。"""
        r = QRectF(rect).adjusted(10, 2, -10, -2)
        return QRectF(r.right() - cls.CHEV_W - 6, r.top(),
                      cls.CHEV_W, r.height())

    def paint(self, p, option, index):  # noqa: N802
        e = index.data(Qt.ItemDataRole.UserRole)
        if not e:
            return
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(option.rect).adjusted(10, 2, -10, -2)
        sel = bool(option.state & QStyle.StateFlag.State_Selected)
        hov = bool(option.state & QStyle.StateFlag.State_MouseOver)

        if sel:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(QColor(ACCENT)))
            p.drawRoundedRect(r, 9, 9)
        elif hov:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(QColor("#eef1f5")))
            p.drawRoundedRect(r, 9, 9)

        icon_col = QColor("#ffffff") if sel else QColor("#f2b355")
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(icon_col))
        p.drawPath(folder_path(QRectF(r.left() + 14, r.center().y() - 9, 21, 19),
                               icon_col))

        x = r.left() + 48
        right_pad = 16
        if e.get("kids"):
            right_pad += self.CHEV_W
        if e.get("use"):
            right_pad += 52
        avail = r.width() - 48 - right_pad

        # 名称
        f1 = fnt(14, QFont.Weight.DemiBold)
        p.setFont(f1)
        p.setPen(QPen(QColor("#ffffff") if sel else QColor(TEXT)))
        nm = QFontMetrics(f1).elidedText(e["name"],
                                         Qt.TextElideMode.ElideRight, int(avail))
        p.drawText(QRectF(x, r.top() + 9, avail, 20),
                   int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), nm)

        # 上级路径
        parent = os.path.dirname(e["rel"])
        sub = parent if parent else str(core.root())
        f2 = fnt(11)
        p.setFont(f2)
        p.setPen(QPen(QColor("#c9d8f5") if sel else QColor(FAINT)))
        sub = QFontMetrics(f2).elidedText(sub, Qt.TextElideMode.ElideMiddle,
                                          int(avail))
        p.drawText(QRectF(x, r.top() + 29, avail, 16),
                   int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), sub)

        if e.get("use"):
            f3 = fnt(10, QFont.Weight.DemiBold)
            p.setFont(f3)
            p.setPen(QPen(QColor("#dcE7ff") if sel else QColor(FAINT)))
            off = self.CHEV_W + 6 if e.get("kids") else 4
            p.drawText(QRectF(r.right() - off - 46, r.top(), 42, r.height()),
                       int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
                       t("uses", n=e["use"]))

        # 行尾「›」—— 有下级才画，鼠标点这里进去（悬停整行即高亮，够用）
        if e.get("kids"):
            cr = self.chevron_rect(option.rect)
            p.setFont(fnt(15, QFont.Weight.DemiBold))
            p.setPen(QPen(QColor("#cfe0ff") if sel else
                          (QColor(ACCENT) if hov else QColor("#c2c8d0"))))
            p.drawText(cr, int(Qt.AlignmentFlag.AlignCenter), "›")
        p.restore()


class DirView(QListView):
    """行尾「›」单独响应：点它进下一层，点行内其它地方＝移入。"""

    chevronClicked = Signal(QModelIndex)
    rowClicked = Signal(QModelIndex)

    def mousePressEvent(self, evt):  # noqa: N802
        if evt.button() == Qt.MouseButton.LeftButton:
            idx = self.indexAt(evt.position().toPoint())
            if idx.isValid():
                e = idx.data(Qt.ItemDataRole.UserRole)
                if e and e.get("kids"):
                    rect = self.visualRect(idx)
                    if DirDelegate.chevron_rect(rect).contains(evt.position()):
                        self.chevronClicked.emit(idx)
                        return
                self.rowClicked.emit(idx)
                return
        super().mousePressEvent(evt)


class DirModel(QAbstractListModel):
    def __init__(self):
        super().__init__()
        self.rows = []

    def set_rows(self, rows):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):  # noqa: N802
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self.rows):
            return None
        e = self.rows[index.row()]
        if role == Qt.ItemDataRole.UserRole:
            return e
        if role == Qt.ItemDataRole.DisplayRole:
            return e["name"]
        return None

    def entry(self, row):
        return self.rows[row] if 0 <= row < len(self.rows) else None


class Tag(QLabel):
    def __init__(self, text="", fg=ACCENT, bg="#eaf0ff"):
        super().__init__(text)
        self.setFont(fnt(11, QFont.Weight.DemiBold))
        self.setStyleSheet(
            f"color:{fg};background:{bg};border-radius:9px;padding:1px 8px;")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedHeight(20)


class Window(QWidget):
    quit_app = Signal()

    def __init__(self, files, preset_dir=None, quick=False):
        super().__init__()
        self.files = [f for f in files if os.path.exists(f)]
        self.preset_dir = preset_dir
        self.quick = quick
        self.idx = core.Index()
        self.scope = None          # 当前浏览到哪一层（rel 路径），None = 根
        self._drag = None
        self._busy = False

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowTitle(t("app.title"))
        self.setAcceptDrops(True)
        if (ASSETS / "app.ico").exists():
            self.setWindowIcon(QIcon(str(ASSETS / "app.ico")))

        self.resize(660, 640)
        self._build()
        self._center()
        self._refresh()

        if self.preset_dir:
            QTimer.singleShot(20, self._run_preset)
        else:
            QTimer.singleShot(40, self._autoselect)

    # ------------------------------------------------------------ 布局
    def _build(self):
        self.M = 20
        self.RADIUS = 15

        outer = QVBoxLayout(self)
        outer.setContentsMargins(self.M, self.M, self.M, self.M)

        self.card = QWidget(self)
        self.card.setStyleSheet("background:transparent;")
        outer.addWidget(self.card)

        v = QVBoxLayout(self.card)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        v.addWidget(self._header())
        v.addWidget(self._line())
        v.addWidget(self._search_area())
        v.addWidget(self._list_area(), 1)
        v.addWidget(self._line())
        v.addWidget(self._footer())

    def _header(self):
        w = QWidget()
        w.setFixedHeight(56)
        h = QHBoxLayout(w)
        h.setContentsMargins(PAD, 0, 12, 0)
        h.setSpacing(10)

        ic = QLabel()
        if (ASSETS / "app.png").exists():
            ic.setPixmap(QPixmap(str(ASSETS / "app.png")).scaled(
                20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        h.addWidget(ic)

        lbl = QLabel(t("app.title"))
        lbl.setFont(fnt(15, QFont.Weight.DemiBold))
        lbl.setStyleSheet(f"color:{TEXT};")
        h.addWidget(lbl)

        self.tag_count = Tag("", ACCENT, "#eaf0ff")
        h.addWidget(self.tag_count)
        h.addStretch(1)

        self.btn_undo = self._link_btn(t("btn.undo"), self._undo_last)
        h.addWidget(self.btn_undo)

        self.btn_cfg = self._link_btn(t("btn.settings"), self._open_settings)
        h.addWidget(self.btn_cfg)

        x = QPushButton("✕")
        x.setFixedSize(28, 28)
        x.setCursor(Qt.CursorShape.PointingHandCursor)
        x.setFont(fnt(12))
        x.setStyleSheet(
            "QPushButton{color:#a2a8b0;background:transparent;border:none;"
            "border-radius:14px;}"
            "QPushButton:hover{background:#fdecea;color:#d93a2b;}")
        x.clicked.connect(self.close)
        h.addWidget(x)
        return w

    def _link_btn(self, text, slot):
        b = QPushButton(text)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setFont(fnt(11))
        b.setFixedHeight(26)
        b.setStyleSheet(
            "QPushButton{color:#8a9099;background:transparent;border:none;"
            "padding:0 8px;border-radius:7px;}"
            "QPushButton:hover{color:#2f6fed;background:#eef3ff;}")
        b.clicked.connect(slot)
        return b

    def _line(self):
        w = QWidget()
        w.setFixedHeight(1)
        w.setStyleSheet(f"background:{BORDER};")
        return w

    def _search_area(self):
        w = QWidget()
        s = QVBoxLayout(w)
        s.setContentsMargins(PAD, 14, PAD, 10)
        s.setSpacing(8)

        self.edit = QLineEdit()
        self.edit.setPlaceholderText(t("search.placeholder"))
        self.edit.setFont(fnt(16))
        self.edit.setFixedHeight(44)
        self.edit.setStyleSheet(
            f"QLineEdit{{background:{CARD};border:1px solid {BORDER};"
            f"border-radius:11px;padding-left:14px;padding-right:12px;color:{TEXT};"
            "selection-background-color:#2f6fed;}"
            "QLineEdit:focus{background:#ffffff;border:1px solid #2f6fed;}")
        self.edit.textChanged.connect(self._on_typing)
        self.edit.returnPressed.connect(self._commit)
        self.edit.installEventFilter(self)

        s.addWidget(self.edit)

        # 面包屑：显示当前浏览到哪一层，点任一段可回去
        self.crumb_bar = QWidget()
        self.crumb_bar.setFixedHeight(26)
        cb = QHBoxLayout(self.crumb_bar)
        cb.setContentsMargins(0, 0, 0, 0)
        cb.setSpacing(2)
        self._crumb_layout = cb
        cb.addStretch(1)
        s.addWidget(self.crumb_bar)

        row = QHBoxLayout()
        row.setSpacing(6)
        self.tag_guess = Tag("", OK, "#e7f6ee")
        self.tag_guess.hide()
        row.addWidget(self.tag_guess)

        self.hint = QLabel("")
        self.hint.setFont(fnt(11))
        self.hint.setStyleSheet(f"color:{SUBTLE};")
        row.addWidget(self.hint)
        row.addStretch(1)
        s.addLayout(row)
        return w

    def _list_area(self):
        self.model = DirModel()
        self.view = DirView()
        self.view.setModel(self.model)
        self.view.setItemDelegate(DirDelegate())
        self.view.setFrameShape(QListView.Shape.NoFrame)
        self.view.setMouseTracking(True)
        self.view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.view.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.view.setStyleSheet(
            "QListView{background:transparent;border:none;outline:none;}"
            "QScrollBar:vertical{background:transparent;width:9px;margin:2px;}"
            "QScrollBar::handle:vertical{background:#d3d8de;border-radius:4px;"
            "min-height:30px;}"
            "QScrollBar::handle:vertical:hover{background:#bcc3cb;}"
            "QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}"
            "QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical"
            "{background:transparent;}")
        self.view.setContentsMargins(6, 0, 6, 6)
        self.view.rowClicked.connect(self._on_row_click)
        self.view.chevronClicked.connect(self._on_chevron_click)
        return self.view

    def _on_row_click(self, idx):
        """点行身 = 移入这个目录。"""
        self.view.setCurrentIndex(idx)
        self._commit()

    def _on_chevron_click(self, idx):
        """点「›」= 进入这个目录看下级。"""
        e = self.model.entry(idx.row())
        if not e:
            return
        self._enter(e)

    def _footer(self):
        w = QWidget()
        w.setFixedHeight(58)
        f = QHBoxLayout(w)
        f.setContentsMargins(PAD, 0, PAD - 6, 0)
        f.setSpacing(9)

        self.target = QLabel("")
        self.target.setFont(fnt(11))
        self.target.setStyleSheet(f"color:{SUBTLE};")
        self.target.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        f.addWidget(self.target, 1)

        self.btn_open = QPushButton(t("btn.open"))
        self.btn_open.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open.setFont(fnt(12))
        self.btn_open.setFixedHeight(32)
        self.btn_open.setStyleSheet(
            "QPushButton{color:#4b5158;background:#f2f4f7;border:1px solid #e4e7eb;"
            "border-radius:9px;padding:0 14px;}"
            "QPushButton:hover{background:#e9ecf1;}")
        self.btn_open.clicked.connect(self._open_target)
        f.addWidget(self.btn_open)

        self.btn_go = QPushButton(t("btn.move_here"))
        self.btn_go.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_go.setFont(fnt(12, QFont.Weight.DemiBold))
        self.btn_go.setFixedHeight(32)
        self.btn_go.setStyleSheet(
            f"QPushButton{{color:#fff;background:{ACCENT};border:none;"
            "border-radius:9px;padding:0 18px;}"
            f"QPushButton:hover{{background:{ACCENT_DARK};}}"
            "QPushButton:disabled{background:#cbd6ea;}")
        self.btn_go.clicked.connect(self._commit)
        f.addWidget(self.btn_go)
        return w

    def _center(self):
        scr = self.screen() or QGuiApplication.primaryScreen()
        g = scr.availableGeometry()
        self.move(g.center().x() - self.width() // 2,
                  g.center().y() - self.height() // 2 - 24)

    def paintEvent(self, evt):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(self.M, self.M, -self.M, -self.M)

        for i in range(self.M, 0, -1):
            a = int(44 * (i / self.M) ** 3)
            p.setPen(QPen(QColor(15, 23, 40, a), 1))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(
                r.adjusted(-i + 0.5, -i + 5.5, i - 0.5, i + 5.5),
                self.RADIUS + i, self.RADIUS + i)

        p.setPen(QPen(QColor(BORDER), 1))
        p.setBrush(QBrush(QColor(BG)))
        p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5),
                          self.RADIUS, self.RADIUS)
        p.end()

    # ------------------------------------------------------------ 数据
    def _on_typing(self, _t=""):
        self.tag_guess.hide()
        self._refresh()

    def _refresh(self):
        q = self.edit.text().strip()
        rows = self.idx.search(self.edit.text(), scope=self.scope)
        # 在根层时，最前面插一条「放到 D:\Work 本身」—— 文件要直接落在根下
        if not q and not self.scope:
            rows = [self._root_entry()] + rows
        self.model.set_rows(rows[:400])
        if self.model.rowCount():
            self.view.setCurrentIndex(self.model.index(0))

        # 提示语
        if q:
            self.hint.setText(t("hint.search_scope") if self.scope
                              else t("hint.search_all"))
        elif self.scope:
            self.hint.setText(t("hint.browse_sub"))
        else:
            self.hint.setText(t("hint.browse_root"))
        self._build_crumbs()
        self._update_footer()

    def _root_entry(self):
        """根目录本身的伪条目，用来把文件直接放进 D:\\Work。"""
        base = self.idx.base
        return {"abs": str(base), "rel": "", "name": t("entry.root", path=base),
                "depth": 0, "use": 0, "kids": True, "is_root": True}

    def _build_crumbs(self):
        """面包屑：root > sub > sub...；每段可单独点。"""
        lay = self._crumb_layout
        while lay.count():
            it = lay.takeAt(0)
            w = it.widget()
            if w:
                w.deleteLater()
            else:
                del it

        base = self.idx.base
        segs = [(None, str(base))]
        if self.scope:
            acc = ""
            for part in self.scope.split(os.sep):
                acc = part if not acc else acc + os.sep + part
                segs.append((acc, part))

        for i, (rel, label) in enumerate(segs):
            if i:
                sep = QLabel("›")
                sep.setFont(fnt(11))
                sep.setStyleSheet(f"color:{FAINT};")
                lay.addWidget(sep)
            last = i == len(segs) - 1
            b = QPushButton(label)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFont(fnt(11, QFont.Weight.DemiBold if last else QFont.Weight.Normal))
            b.setFixedHeight(22)
            b.setStyleSheet(
                "QPushButton{border:none;background:transparent;padding:0 4px;"
                f"color:{TEXT if last else ACCENT};border-radius:5px;}}"
                "QPushButton:hover{background:#eef3ff;}")
            b.clicked.connect(lambda _c=False, r=rel: self._go_scope(r))
            lay.addWidget(b)

        # 「根目录」按钮 —— 一键回到最顶层（也能把文件直接放根下）
        if self.scope:
            up = QPushButton(t("crumb.up"))
            up.setCursor(Qt.CursorShape.PointingHandCursor)
            up.setFont(fnt(11))
            up.setFixedHeight(22)
            up.setStyleSheet(
                "QPushButton{border:none;background:transparent;padding:0 6px;"
                f"color:{SUBTLE};border-radius:5px;}}"
                "QPushButton:hover{background:#eef3ff;color:#2f6fed;}")
            up.clicked.connect(lambda: self._go_scope(None))
            lay.addStretch(1)
            lay.addWidget(up)
        else:
            lay.addStretch(1)

    def _go_scope(self, rel):
        self.scope = rel
        self.edit.blockSignals(True)
        self.edit.clear()
        self.edit.blockSignals(False)
        self._refresh()
        self.edit.setFocus()

    def _enter(self, entry):
        """进入某个目录，看它的下级。"""
        if entry.get("is_root"):
            self._go_scope(None)
            return
        self._go_scope(entry["rel"])

    def _current(self):
        i = self.view.currentIndex()
        return self.model.entry(i.row()) if i.isValid() else None

    def _autoselect(self):
        self.edit.setFocus()
        if not self.files:
            return
        for p in self.files:
            g, hit = self.idx.guess(os.path.basename(p))
            if not g:
                continue
            self.edit.blockSignals(True)
            self.edit.setText(hit)
            self.edit.blockSignals(False)
            self._refresh()
            for r, e in enumerate(self.model.rows):
                if e["rel"] == g["rel"]:
                    self.view.setCurrentIndex(self.model.index(r))
                    self.view.scrollTo(self.model.index(r))
                    break
            self.tag_guess.setText(t("tag.guessed", hit=hit))
            self.tag_guess.show()
            self._update_footer()
            return

    def _run_preset(self):
        """右键子菜单点了具体一级目录。"""
        target = self.preset_dir
        if not self.files:
            self.edit.setFocus()
            return
        if self.quick:
            # 直接移入，不弹窗
            self._move_to(target)
            return
        # 打开窗口并预选好该目录，让用户看一眼再回车
        self.edit.blockSignals(True)
        self.edit.setText(os.path.basename(target))
        self.edit.blockSignals(False)
        self._refresh()
        for r, e in enumerate(self.model.rows):
            if os.path.normcase(e["abs"]) == os.path.normcase(target):
                self.view.setCurrentIndex(self.model.index(r))
                self.view.scrollTo(self.model.index(r))
                break
        self._update_footer()
        self.edit.setFocus()

    def _update_footer(self):
        n = len(self.files)
        size = 0
        for p in self.files:
            try:
                size += os.path.getsize(p)
            except OSError:
                pass
        self.tag_count.setText(t("count.files", n=n, size=core.human_size(size)) if n else t("count.pick"))
        e = self._current()
        if not e:
            self.target.setText(t("target.none"))
            self.btn_go.setEnabled(False)
            return
        if e.get("is_root"):
            self.target.setText("→  " + e["abs"] + t("target.root_note"))
        else:
            self.target.setText("→  " + e["abs"])
        self.btn_go.setEnabled(bool(self.files))

    # ------------------------------------------------------------ 动作
    def _move_to(self, target):
        results = core.do_move(self.files, target)
        ok = [r for r in results if r[2]]
        bad = [r for r in results if not r[2]]
        name = os.path.basename(target)
        try:
            self.idx.bump(os.path.relpath(target, str(self.idx.base)))
        except Exception:
            pass
        if bad:
            msg = "；".join(os.path.basename(s) + "：" + err
                           for s, _d, _o, err in bad[:2])
            self._toast(t("toast.partial", ok=len(ok), bad=len(bad), msg=msg), False)
            return
        self._toast(t("toast.moved", name=name, n=len(ok)), True, close=True)

    def _commit(self):
        if self._busy:
            return
        e = self._current()
        if not e:
            return
        if not self.files:
            self._toast(t("toast.no_files"), False)
            return
        self._busy = True
        self._move_to(e["abs"])
        self._busy = False

    def _open_target(self):
        e = self._current()
        if e:
            os.startfile(e["abs"])

    def _open_settings(self):
        try:
            import subprocess
            subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe")
                              if sys.executable.endswith("python.exe")
                              else sys.executable,
                              str(APPDIR / "settings.pyw")])
        except Exception as ex:  # noqa: BLE001
            self._toast(t("toast.settings_fail", err=ex), False)

    def _new_folder(self):
        from PySide6.QtWidgets import QInputDialog
        base = self._current()
        parent = base["abs"] if base else str(self.idx.base)
        name, ok = QInputDialog.getText(self, t("dlg.newfolder.title"), t("dlg.newfolder.prompt", parent=parent))
        if not ok or not name.strip():
            return
        name = name.strip().replace("\\", "").replace("/", "")
        try:
            (Path(parent) / name).mkdir(parents=True, exist_ok=True)
        except OSError as ex:
            self._toast(t("toast.mkdir_fail", err=ex), False)
            return
        self.idx.reload()
        self.edit.setText(name)
        self._refresh()

    def _undo_last(self):
        batches = core.group_batches(core.load_records())
        if not batches:
            self._toast(t("toast.no_undo"), False)
            return
        _t, d, items = batches[0]
        ok, bad = core.undo_batch(items)
        self.idx.reload()
        if ok:
            self._toast(t("toast.undone", n=len(ok), name=os.path.basename(d)), True)
        else:
            self._toast(t("toast.undo_fail", err=(bad[0][1] if bad else "?")), False)
        self._refresh()

    # ------------------------------------------------------------ 反馈
    def _toast(self, text, good=True, close=False):
        self.hint.setText(text if text.startswith(("✓", "!")) else
                          (("✓  " if good else "!  ") + text))
        self.hint.setStyleSheet(f"color:{OK if good else ERR};"
                                f"font-size:11px;")
        if close:
            QTimer.singleShot(560, self._fade_out)

    def _fade_out(self):
        self.anim = QPropertyAnimation(self, b"windowOpacity", self)
        self.anim.setDuration(160)
        self.anim.setStartValue(1.0)
        self.anim.setEndValue(0.0)
        self.anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self.anim.finished.connect(self.close)
        self.anim.start()

    # ------------------------------------------------------------ 交互
    def eventFilter(self, obj, evt):  # noqa: N802
        if obj is self.edit and evt.type() == evt.Type.KeyPress:
            k, mods = evt.key(), evt.modifiers()
            if k in (Qt.Key.Key_Down, Qt.Key.Key_Up,
                     Qt.Key.Key_PageDown, Qt.Key.Key_PageUp):
                self._step({Qt.Key.Key_Down: 1, Qt.Key.Key_Up: -1,
                            Qt.Key.Key_PageDown: 8, Qt.Key.Key_PageUp: -8}[k])
                return True
            if k == Qt.Key.Key_Escape:
                self.close()
                return True
            if k == Qt.Key.Key_N and mods & Qt.KeyboardModifier.ControlModifier:
                self._new_folder()
                return True
            if k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                if mods & Qt.KeyboardModifier.ControlModifier:
                    self._open_target()
                else:
                    self._commit()
                return True
        return super().eventFilter(obj, evt)

    def _step(self, delta):
        i = self.view.currentIndex()
        row = max(0, min(self.model.rowCount() - 1, i.row() + delta))
        self.view.setCurrentIndex(self.model.index(row))
        self.view.scrollTo(self.model.index(row))
        self._update_footer()

    def mousePressEvent(self, evt):  # noqa: N802
        if evt.button() == Qt.MouseButton.LeftButton:
            self._drag = (evt.globalPosition().toPoint()
                          - self.frameGeometry().topLeft())
        super().mousePressEvent(evt)

    def mouseMoveEvent(self, evt):  # noqa: N802
        if self._drag and evt.buttons() & Qt.MouseButton.LeftButton:
            self.move(evt.globalPosition().toPoint() - self._drag)
        super().mouseMoveEvent(evt)

    def mouseReleaseEvent(self, evt):  # noqa: N802
        self._drag = None
        super().mouseReleaseEvent(evt)

    def add_files(self, paths):
        """单实例：别处又发来文件，追加到当前窗口。"""
        new = [p for p in paths if p not in self.files]
        if not new:
            return
        self.files.extend(new)
        self._refresh()
        if not self.edit.text():
            self._autoselect()
        self.raise_()
        self.activateWindow()
        self.edit.setFocus()

    def dragEnterEvent(self, evt):  # noqa: N802
        if evt.mimeData().hasUrls():
            evt.acceptProposedAction()

    def dropEvent(self, evt):  # noqa: N802
        paths = [u.toLocalFile() for u in evt.mimeData().urls()]
        files = [p for p in paths if os.path.isfile(p)]
        if files:
            self.files = files
            self._refresh()
            if not self.edit.text():
                self._autoselect()

    def showEvent(self, evt):  # noqa: N802
        super().showEvent(evt)
        self.edit.setFocus()


def _pythonw():
    """找到无控制台的解释器，用于拉起设置面板。"""
    exe = Path(sys.executable)
    cand = exe.with_name("pythonw.exe")
    if cand.exists():
        return str(cand)
    return str(exe)


def main():
    argv = sys.argv[1:]
    preset = None
    quick = "--quick" in argv
    if "--to" in argv:
        i = argv.index("--to")
        if i + 1 < len(argv):
            preset = argv[i + 1]

    skip = {"--to", preset, "--quick", "--list-argv"}
    files = [a for a in argv if a not in skip and os.path.exists(a)]

    if "--list-argv" in argv:
        print(repr(argv))
        return

    # 语言：先按配置初始化，界面文字全部从 i18n 取
    cfg = core.load_config()
    i18n.set_lang(i18n.resolve(cfg.get("lang", "auto")))

    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
    app = QApplication(sys.argv)
    app.setApplicationName(t("app.name"))
    app.setQuitOnLastWindowClosed(True)
    if (ASSETS / "app.ico").exists():
        app.setWindowIcon(QIcon(str(ASSETS / "app.ico")))

    # ---- 单实例 ----
    # 多选时 Windows 可能为每个文件各起一个进程；这里把它们合并进
    # 已经开着的那个窗口，避免屏幕上蹦出五六个一样的框。
    files = [os.path.normpath(f) for f in files]
    sock = QLocalSocket()
    sock.connectToServer(PIPE)
    if sock.waitForConnected(250):
        payload = "\n".join(files) if files else "--focus--"
        sock.write(payload.encode("utf-8"))
        sock.flush()
        sock.waitForBytesWritten(500)
        sock.disconnectFromServer()
        return

    QLocalServer.removeServer(PIPE)
    server = QLocalServer()

    # 首次使用：根目录还不存在时，直接开设置面板让用户选
    cfg2 = core.load_config()
    if not Path(cfg2["root"]).exists():
        try:
            import subprocess
            subprocess.Popen([_pythonw(), str(APPDIR / "settings.pyw")])
        except Exception:
            pass

    w = Window(files, preset, quick)

    def on_conn():
        c = server.nextPendingConnection()
        if not c:
            return
        buf = []

        def got():
            buf.append(bytes(c.readAll()).decode("utf-8", "replace"))

        def fin():
            try:
                c.disconnectFromServer()
            except Exception:
                pass
            raw = "".join(buf)
            paths = [p for p in raw.splitlines()
                     if p and p != "--focus--" and os.path.exists(p)]
            if paths:
                w.add_files(paths)
            else:
                w.raise_()
                w.activateWindow()
                w.edit.setFocus()

        c.readyRead.connect(got)
        c.disconnected.connect(fin)

    server.newConnection.connect(on_conn)
    server.listen(PIPE)

    w.setWindowOpacity(0.0)
    w.show()
    a = QPropertyAnimation(w, b"windowOpacity", w)
    a.setDuration(120)
    a.setStartValue(0.0)
    a.setEndValue(1.0)
    a.setEasingCurve(QEasingCurve.Type.OutCubic)
    a.start()
    w._in = a
    w._server = server
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
