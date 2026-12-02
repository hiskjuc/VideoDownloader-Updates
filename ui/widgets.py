"""
Widgets personalizados para o Design System VANO:
- ContentBackgroundWidget: container central limpo com superfície base em camadas
- ThemeToggleWidget: controle pill de alternância entre Light Mode e Dark Mode
- SidebarNavButton: botões da barra lateral vertical com estado ativo/inativo
- MediaPreviewCard: cartão discreto de resumo da mídia identificada (título, duração e plataforma)
"""

from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtWidgets import QWidget, QPushButton, QFrame, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtGui import (
    QPainter, QColor, QMouseEvent
)

from ui.icons import (
    get_sun_icon_pixmap, get_moon_icon_pixmap,
    get_home_icon, get_settings_icon, get_info_icon,
    get_media_pixmap
)
from ui.theme import get_theme_palette


class ContentBackgroundWidget(QWidget):
    """
    Widget container da área principal usando o fundo neutro em camadas do Design System VANO.
    """
    def __init__(self, theme: str = "light", parent: QWidget = None):
        super().__init__(parent)
        self.theme = theme
        self.setAttribute(Qt.WA_OpaquePaintEvent, False)

    def set_theme(self, theme: str):
        self.theme = theme
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        palette = get_theme_palette(self.theme)
        painter.fillRect(self.rect(), QColor(palette["window_bg"]))
        painter.end()


class ThemeToggleWidget(QWidget):
    """
    Controle pill para alternar entre Light Mode e Dark Mode.
    """
    theme_toggled = Signal(str)

    def __init__(self, current_theme: str = "light", parent: QWidget = None):
        super().__init__(parent)
        self.theme = current_theme
        self.setFixedSize(62, 28)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(self.tr("Alternar tema (Claro / Escuro)"))

    def set_theme(self, theme: str):
        if self.theme != theme:
            self.theme = theme
            self.update()

    def retranslate_ui(self):
        self.setToolTip(self.tr("Alternar tema (Claro / Escuro)"))

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            new_theme = "dark" if self.theme == "light" else "light"
            self.theme = new_theme
            self.update()
            self.theme_toggled.emit(new_theme)
        super().mousePressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        is_dark = (self.theme == "dark")
        palette = get_theme_palette(self.theme)

        bg_color = QColor("#1A202C") if is_dark else QColor("#E2E8F0")
        border_color = QColor("#333C4D") if is_dark else QColor("#CBD5E1")

        painter.setBrush(bg_color)
        painter.setPen(border_color)
        painter.drawRoundedRect(0.5, 0.5, 61.0, 27.0, 13.5, 13.5)

        indicator_x = 36.5 if is_dark else 2.5
        painter.setBrush(QColor(palette["accent_blue"]))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(indicator_x, 2.5, 23.0, 23.0))

        sun_color = "#FFFFFF" if not is_dark else "#94A3B8"
        sun_pm = get_sun_icon_pixmap(color=sun_color, size=15)
        painter.drawPixmap(6, 6, sun_pm)

        moon_color = "#FFFFFF" if is_dark else "#64748B"
        moon_pm = get_moon_icon_pixmap(color=moon_color, size=15)
        painter.drawPixmap(40, 6, moon_pm)

        painter.end()


class SidebarNavButton(QPushButton):
    """
    Botão de navegação da barra lateral vertical (44x44, cantos arredondados).
    """
    def __init__(self, page_index: int, icon_type: str, tooltip: str = "", parent: QWidget = None):
        super().__init__(parent)
        self.page_index = page_index
        self.icon_type = icon_type
        self.is_active = False
        self.current_theme = "light"

        self.setFixedSize(44, 44)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(tooltip)
        self.setProperty("class", "navButton")

    def set_theme_and_active(self, theme: str, is_active: bool):
        self.current_theme = theme
        self.is_active = is_active
        self.setProperty("active", "true" if is_active else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self._update_icon()

    def _update_icon(self):
        palette = get_theme_palette(self.current_theme)
        if self.is_active:
            icon_color = "#FFFFFF"
            filled = True
        else:
            icon_color = palette["nav_icon_inactive"]
            filled = False

        if self.icon_type == "home":
            self.setIcon(get_home_icon(color=icon_color, size=22, filled=filled))
        elif self.icon_type == "settings":
            self.setIcon(get_settings_icon(color=icon_color, size=22))
        elif self.icon_type == "info":
            self.setIcon(get_info_icon(color=icon_color, size=22))
        self.setIconSize(self.icon().actualSize(self.size()))


class MediaPreviewCard(QFrame):
    """
    Cartão compacto exibindo metadados da mídia analisada (título original, duração e plataforma).
    Os metadados originais da mídia nunca são traduzidos.
    """
    def __init__(self, theme: str = "light", parent: QWidget = None):
        super().__init__(parent)
        self.setObjectName("mediaPreviewCard")
        self.current_theme = theme

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)

        self.lbl_icon = QLabel()
        self.lbl_icon.setFixedSize(24, 24)
        self.lbl_icon.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_icon)

        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(2)

        self.lbl_title = QLabel("")
        self.lbl_title.setObjectName("mediaPreviewTitle")
        self.lbl_title.setWordWrap(True)
        text_col.addWidget(self.lbl_title)

        self.lbl_meta = QLabel("")
        self.lbl_meta.setObjectName("mediaPreviewMeta")
        text_col.addWidget(self.lbl_meta)

        layout.addLayout(text_col, 1)
        self.update_theme(theme)
        self.hide()

    def update_theme(self, theme: str):
        self.current_theme = theme
        palette = get_theme_palette(theme)
        self.lbl_icon.setPixmap(get_media_pixmap(palette["accent_blue"], 20))

    @staticmethod
    def _format_duration(seconds) -> str:
        if seconds is None:
            return ""
        try:
            total = int(seconds)
            if total <= 0:
                return ""
            m, s = divmod(total, 60)
            h, m = divmod(m, 60)
            if h > 0:
                return f"{h:02d}:{m:02d}:{s:02d}"
            return f"{m:02d}:{s:02d}"
        except (TypeError, ValueError):
            return ""

    def set_media_info(self, info: dict):
        title = (info.get("title") or "").strip()
        extractor = (info.get("extractor") or "").strip()
        dur_str = self._format_duration(info.get("duration"))

        if not title:
            self.hide()
            return

        self.lbl_title.setText(title)
        meta_parts = []
        if extractor and extractor.lower() != "desconhecido":
            meta_parts.append(extractor.capitalize())
        if dur_str:
            meta_parts.append(dur_str)
        self.lbl_meta.setText("  •  ".join(meta_parts))
        self.lbl_meta.setVisible(bool(meta_parts))
        self.show()

    def clear_info(self):
        self.lbl_title.setText("")
        self.lbl_meta.setText("")
        self.hide()
