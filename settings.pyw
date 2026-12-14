# -*- coding: utf-8 -*-
"""settings.pyw — 「放入工作目录」设置面板 / Settings: root folder, menu, language."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtCore import QRectF, Qt  # noqa: E402
from PySide6.QtGui import QBrush, QColor, QFont, QIcon, QPainter, QPen  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication, QCheckBox, QComboBox, QFileDialog, QHBoxLayout, QLabel,
    QLineEdit, QMessageBox, QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

import core  # noqa: E402
import i18n  # noqa: E402
from i18n import t  # noqa: E402

BG = "#ffffff"
CARD = "#f4f6f8"
BORDER = "#e4e7eb"
TEXT = "#17191d"
SUBTLE = "#8a9099"
ACCENT = "#2f6fed"


def font(size, weight=QFont.Weight.Normal):
    f = QFont(i18n.font_family())
    f.setPixelSize(size)
    f.setWeight(weight)
    return f


class Settings(QWidget):
    M = 20
    RADIUS = 15

    def __init__(self):
        super().__init__()
        self.cfg = core.load_config()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowTitle(t("set.title") + " — " + t("app.name"))
        ico = core.ASSETS / "app.ico"
        if ico.exists():
            self.setWindowIcon(QIcon(str(ico)))
        self.resize(600, 540)
        self._drag = None
        self._build()
        self._center()

    # ---------------------------------------------------------- 布局
    def _build(self):
        """把整块内容装进一个自持的容器，方便切换语言时整体换掉。"""
        self._outer = QVBoxLayout(self)
        self._outer.setContentsMargins(self.M, self.M, self.M, self.M)
        self._fill()

    def _fill(self):
        self._outer.setContentsMargins(self.M, self.M, self.M, self.M)
        card = QWidget()
        card.setStyleSheet("background:transparent;")
        self._outer.addWidget(card)

        v = QVBoxLayout(card)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        v.addWidget(self._header())
        v.addWidget(self._hline())

        body = QWidget()
        b = QVBoxLayout(body)
        b.setContentsMargins(24, 18, 24, 16)
        b.setSpacing(14)

        # --- 语言 ---
        b.addWidget(self._label(t("lang.label")))
        self.cb_lang = QComboBox()
        self.cb_lang.setFixedHeight(34)
        self.cb_lang.setFont(font(12))
        self.cb_lang.setStyleSheet(self._combo_qss())
        for key, label in (("auto", t("lang.auto")),
                           ("zh", t("lang.zh")),
                           ("en", t("lang.en"))):
            self.cb_lang.addItem(label, key)
        cur = self.cfg.get("lang", "auto")
        idx = self.cb_lang.findData(cur)
        self.cb_lang.setCurrentIndex(max(0, idx))
        self.cb_lang.currentIndexChanged.connect(self._on_lang_changed)
        b.addWidget(self.cb_lang)
        b.addWidget(self._hint(t("set.lang_hint")))

        b.addWidget(self._hline())

        # --- 工作目录根 ---
        b.addWidget(self._label(t("set.root")))
        row = QHBoxLayout()
        row.setSpacing(8)
        self.ed_root = QLineEdit(self.cfg["root"])
        self.ed_root.setFont(font(13))
        self.ed_root.setFixedHeight(36)
        self.ed_root.setStyleSheet(self._input_qss())
        row.addWidget(self.ed_root, 1)
        btn = QPushButton(t("set.browse"))
        btn.setFixedHeight(36)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFont(font(12))
        btn.setStyleSheet(self._btn_qss())
        btn.clicked.connect(self._browse)
        row.addWidget(btn)
        b.addLayout(row)
        b.addWidget(self._hint(t("set.root_hint")))

        # --- 菜单 ---
        b.addWidget(self._hline())
        b.addWidget(self._label(t("set.menu")))
        row2 = QHBoxLayout()
        row2.setSpacing(8)
        lab = QLabel(t("set.menu_count"))
        lab.setFont(font(12))
        lab.setStyleSheet(f"color:{TEXT};")
        row2.addWidget(lab)
        self.sp_count = QSpinBox()
        self.sp_count.setRange(0, 25)
        self.sp_count.setValue(int(self.cfg.get("menu_count", 8)))
        self.sp_count.setFixedHeight(32)
        self.sp_count.setMinimumWidth(104)
        self.sp_count.setFont(font(12))
        self.sp_count.setStyleSheet(self._input_qss())
        row2.addWidget(self.sp_count)
        row2.addWidget(self._qlab(t("set.menu_count_suffix")))
        row2.addStretch(1)
        b.addLayout(row2)

        self.cb_quick = QCheckBox(t("set.quick"))
        self.cb_quick.setFont(font(12))
        self.cb_quick.setChecked(bool(self.cfg.get("quick_move", False)))
        self.cb_quick.setStyleSheet(f"color:{TEXT};")
        b.addWidget(self.cb_quick)
        b.addWidget(self._hint(t("set.quick_hint")))

        b.addStretch(1)

        # --- 底部 ---
        b.addWidget(self._hline())
        foot = QHBoxLayout()
        foot.setSpacing(8)
        self.status = QLabel("")
        self.status.setFont(font(11))
        self.status.setStyleSheet(f"color:{SUBTLE};")
        foot.addWidget(self.status, 1)

        self.btn_install = QPushButton(t("set.reinstall"))
        self.btn_install.setFixedHeight(32)
        self.btn_install.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_install.setFont(font(12))
        self.btn_install.setStyleSheet(self._btn_qss())
        self.btn_install.clicked.connect(self._reinstall)
        foot.addWidget(self.btn_install)

        self.btn_save = QPushButton(t("set.save"))
        self.btn_save.setFixedHeight(32)
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.setFont(font(12, QFont.Weight.DemiBold))
        self.btn_save.setStyleSheet(
            f"QPushButton{{color:#fff;background:{ACCENT};border:none;"
            "border-radius:9px;padding:0 18px;}"
            "QPushButton:hover{background:#2557c9;}")
        self.btn_save.clicked.connect(self._save)
        foot.addWidget(self.btn_save)
        b.addLayout(foot)

        v.addWidget(body)

    def _header(self):
        w = QWidget()
        w.setFixedHeight(56)
        h = QHBoxLayout(w)
        h.setContentsMargins(24, 0, 14, 0)
        h.setSpacing(10)
        ic = QLabel()
        if (core.ASSETS / "app.png").exists():
            from PySide6.QtGui import QPixmap
            ic.setPixmap(QPixmap(str(core.ASSETS / "app.png")).scaled(
                20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        h.addWidget(ic)
        tt = QLabel(t("set.title"))
        tt.setFont(font(15, QFont.Weight.DemiBold))
        tt.setStyleSheet(f"color:{TEXT};")
        h.addWidget(tt)
        h.addStretch(1)
        close = QPushButton("✕")
        close.setFixedSize(28, 28)
        close.setCursor(Qt.CursorShape.PointingHandCursor)
        close.setStyleSheet(
            "QPushButton{color:#a2a8b0;background:transparent;border:none;"
            "border-radius:14px;}"
            "QPushButton:hover{background:#fdecea;color:#d93a2b;}")
        close.clicked.connect(self.close)
        h.addWidget(close)
        return w

    def _label(self, text):
        w = QLabel(text)
        w.setFont(font(12, QFont.Weight.DemiBold))
        w.setStyleSheet(f"color:{TEXT};")
        return w

    def _qlab(self, text):
        w = QLabel(text)
        w.setFont(font(12))
        w.setStyleSheet(f"color:{SUBTLE};")
        return w

    def _hint(self, text):
        w = QLabel(text)
        w.setFont(font(11))
        w.setStyleSheet(f"color:{SUBTLE};")
        w.setWordWrap(True)
        return w

    def _hline(self):
        w = QWidget()
        w.setFixedHeight(1)
        w.setStyleSheet(f"background:{BORDER};")
        return w

    def _input_qss(self):
        return (f"QLineEdit,QSpinBox{{background:{CARD};border:1px solid {BORDER};"
                f"border-radius:8px;padding:0 10px;color:{TEXT};}}"
                f"QLineEdit:focus,QSpinBox:focus{{background:#fff;"
                f"border:1px solid {ACCENT};}}")

    def _combo_qss(self):
        return (f"QComboBox{{background:{CARD};border:1px solid {BORDER};"
                f"border-radius:8px;padding:0 10px;color:{TEXT};}}"
                f"QComboBox:hover{{background:#eef1f5;}}"
                "QComboBox::drop-down{border:none;width:22px;}"
                "QComboBox QAbstractItemView{background:#fff;"
                f"border:1px solid {BORDER};selection-background-color:{ACCENT};"
                "selection-color:#fff;outline:none;}")

    def _btn_qss(self):
        return ("QPushButton{color:#4b5158;background:#f2f4f7;"
                "border:1px solid #e4e7eb;border-radius:8px;padding:0 12px;}"
                "QPushButton:hover{background:#e9ecf1;}")

    def _center(self):
        scr = self.screen() or QApplication.primaryScreen()
        g = scr.availableGeometry()
        self.move(g.center().x() - self.width() // 2,
                  g.center().y() - self.height() // 2)

    def paintEvent(self, evt):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(self.M, self.M, -self.M, -self.M)
        for i in range(self.M, 0, -1):
            a = int(44 * (i / self.M) ** 3)
            p.setPen(QPen(QColor(15, 23, 40, a), 1))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(r.adjusted(-i + 0.5, -i + 5.5, i - 0.5, i + 5.5),
                              self.RADIUS + i, self.RADIUS + i)
        p.setPen(QPen(QColor(BORDER), 1))
        p.setBrush(QBrush(QColor(BG)))
        p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5),
                          self.RADIUS, self.RADIUS)
        p.end()

    # ---------------------------------------------------------- 行为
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

    def _on_lang_changed(self, _i):
        """切换语言：存盘 + 立刻重建面板 + 重装右键菜单（菜单文字也要跟着变）。"""
        code = self.cb_lang.currentData()
        self.cfg = self._collect()
        core.save_config(self.cfg)
        i18n.set_lang(i18n.resolve(code))
        pos = self.pos()
        self._rebuild()
        self.move(pos)
        # 右键菜单项的文字是写进注册表的，必须重装才会跟着语言变
        self._reinstall(silent=True)
        self.status.setText(t("set.saved"))
        self.status.setStyleSheet("color:#12915a;")

    def _rebuild(self):
        """切语言：只清掉外层里那个 card，重新填一遍，不动外层 layout 本身。"""
        while self._outer.count():
            it = self._outer.takeAt(0)
            w = it.widget()
            if w:
                w.setParent(None)
                w.deleteLater()
        self.setWindowTitle(t("set.title") + " — " + t("app.name"))
        self._fill()
        self.update()

    def _browse(self):
        d = QFileDialog.getExistingDirectory(
            self, t("set.root"), self.ed_root.text() or str(core.APPDIR))
        if d:
            self.ed_root.setText(os.path.normpath(d))

    def _collect(self):
        self.cfg["root"] = os.path.normpath(self.ed_root.text().strip())
        self.cfg["menu_count"] = int(self.sp_count.value())
        self.cfg["quick_move"] = bool(self.cb_quick.isChecked())
        self.cfg["lang"] = self.cb_lang.currentData()
        return self.cfg

    def _save(self):
        cfg = self._collect()
        root = Path(cfg["root"])
        if not root.exists():
            if QMessageBox.question(
                    self, t("msg.not_exist_title"),
                    t("msg.not_exist_text", path=root)) != QMessageBox.StandardButton.Yes:
                return
            try:
                root.mkdir(parents=True, exist_ok=True)
            except OSError as ex:
                QMessageBox.critical(self, t("msg.create_fail"), str(ex))
                return
        core.save_config(cfg)
        core.Index(root)          # 预热一次，确认能扫
        self._reinstall(silent=True)
        self.status.setText(t("set.saved"))
        self.status.setStyleSheet("color:#12915a;")

    def _reinstall(self, silent=False):
        try:
            import importlib
            import io
            import contextlib
            import install_menu
            importlib.reload(install_menu)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                install_menu.install()
            if not silent:
                self.status.setText(t("set.installed"))
                self.status.setStyleSheet("color:#12915a;")
        except Exception as ex:  # noqa: BLE001
            self.status.setText(t("set.install_fail", err=ex))
            self.status.setStyleSheet("color:#d93a2b;")


def main():
    cfg = core.load_config()
    i18n.set_lang(i18n.resolve(cfg.get("lang", "auto")))

    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
    app = QApplication(sys.argv)
    app.setApplicationName(t("set.title") + " · " + t("app.name"))
    ico = core.ASSETS / "app.ico"
    if ico.exists():
        app.setWindowIcon(QIcon(str(ico)))
    w = Settings()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
