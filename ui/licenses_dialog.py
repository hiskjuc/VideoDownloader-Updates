import os
import sys
import pathlib
from PySide6.QtCore import Qt, QCoreApplication, QUrl
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QPlainTextEdit
)

from ui.theme import get_theme_stylesheet


def get_legal_base_dir() -> pathlib.Path:
    """Resolve o diretório base contendo LICENSE, THIRD_PARTY_NOTICES.md e LICENSES/ (dev ou PyInstaller)."""
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass and (pathlib.Path(meipass) / "THIRD_PARTY_NOTICES.md").exists():
            return pathlib.Path(meipass)
        return pathlib.Path(os.path.dirname(sys.executable))
    return pathlib.Path(__file__).resolve().parent.parent


class LicensesDialog(QDialog):
    """Visualizador integrado dos arquivos de licença do VANO e componentes de terceiros."""

    def __init__(self, theme: str = "light", parent=None):
        super().__init__(parent)
        self.setWindowTitle(QCoreApplication.translate("LicensesDialog", "Licenças e Avisos de Terceiros"))
        self.resize(700, 520)
        self.setMinimumSize(560, 420)
        self.setObjectName("mainWindowWidget")
        self.setStyleSheet(get_theme_stylesheet(theme))

        self.base_dir = get_legal_base_dir()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        lbl_doc = QLabel(QCoreApplication.translate("LicensesDialog", "Documento:"))
        lbl_doc.setObjectName("fieldLabel")
        header_row.addWidget(lbl_doc)

        self.combo_docs = QComboBox()
        self.combo_docs.setObjectName("formatCombo")
        docs = [
            (QCoreApplication.translate("LicensesDialog", "Avisos de Terceiros (THIRD_PARTY_NOTICES.md)"), "THIRD_PARTY_NOTICES.md"),
            (QCoreApplication.translate("LicensesDialog", "Licença do VANO (GPL-3.0-only — LICENSE)"), "LICENSE"),
            (QCoreApplication.translate("LicensesDialog", "FFmpeg & FFprobe (LICENSE-FFMPEG.txt)"), "LICENSE-FFMPEG.txt"),
            (QCoreApplication.translate("LicensesDialog", "Qt / PySide6 (LGPL-3.0-only)"), os.path.join("LICENSES", "LGPL-3.0-only.txt")),
        ]
        for label, rel_path in docs:
            self.combo_docs.addItem(label, rel_path)
        self.combo_docs.currentIndexChanged.connect(self._load_selected_doc)
        header_row.addWidget(self.combo_docs, 1)

        layout.addLayout(header_row)

        self.text_viewer = QPlainTextEdit()
        self.text_viewer.setReadOnly(True)
        self.text_viewer.setObjectName("folderInput")
        mono_font = QFont("Consolas", 10)
        mono_font.setStyleHint(QFont.Monospace)
        self.text_viewer.setFont(mono_font)
        layout.addWidget(self.text_viewer, 1)

        footer_row = QHBoxLayout()
        footer_row.setSpacing(10)

        self.btn_open_folder = QPushButton(
            QCoreApplication.translate("LicensesDialog", "Abrir pasta LICENSES")
        )
        self.btn_open_folder.setObjectName("secondaryActionButton")
        self.btn_open_folder.setCursor(Qt.PointingHandCursor)
        self.btn_open_folder.clicked.connect(self._open_licenses_folder)
        footer_row.addWidget(self.btn_open_folder)

        footer_row.addStretch()

        self.btn_close = QPushButton(QCoreApplication.translate("LicensesDialog", "Fechar"))
        self.btn_close.setObjectName("secondaryActionButton")
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.clicked.connect(self.accept)
        footer_row.addWidget(self.btn_close)

        layout.addLayout(footer_row)
        self._load_selected_doc()

    def _load_selected_doc(self):
        rel_path = self.combo_docs.currentData()
        if not rel_path:
            return
        target = self.base_dir / rel_path
        if target.exists() and target.is_file():
            try:
                content = target.read_text(encoding="utf-8", errors="replace")
                self.text_viewer.setPlainText(content)
                return
            except OSError as e:
                self.text_viewer.setPlainText(
                    QCoreApplication.translate("LicensesDialog", "Erro ao ler arquivo: {err}").format(err=e)
                )
                return
        self.text_viewer.setPlainText(
            QCoreApplication.translate("LicensesDialog", "Arquivo não encontrado: {path}").format(path=str(target))
        )

    def _open_licenses_folder(self):
        lic_dir = self.base_dir / "LICENSES"
        target = lic_dir if lic_dir.is_dir() else self.base_dir
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
