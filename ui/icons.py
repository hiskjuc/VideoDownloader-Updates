import os
import sys
from pathlib import Path
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor
from PySide6.QtSvg import QSvgRenderer


def _get_brand_asset_path(rel_path: str) -> Path:
    """Resolve caminhos de assets oficiais em desenvolvimento ou empacotados via PyInstaller."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_dir = Path(sys._MEIPASS)
    else:
        base_dir = Path(__file__).resolve().parent.parent
    return base_dir / "assets" / "brand" / rel_path


def _render_svg_pixmap(svg_str: str, width: int, height: int) -> QPixmap:
    renderer = QSvgRenderer(QByteArray(svg_str.strip().encode("utf-8")))
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    renderer.render(painter)
    painter.end()
    return pixmap


def _render_svg_file_pixmap(svg_path: Path, width: int, height: int) -> QPixmap:
    svg_text = svg_path.read_text(encoding="utf-8")
    return _render_svg_pixmap(svg_text, width, height)


def _render_svg_icon(svg_str: str, size: int = 24) -> QIcon:
    pixmap = _render_svg_pixmap(svg_str, size, size)
    return QIcon(pixmap)


def get_app_icon() -> QIcon:
    """Retorna o QIcon multirresolução oficial do VANO (Balanced Ribbon)."""
    ico_path = _get_brand_asset_path("vano-app-icon.ico")
    if ico_path.is_file():
        icon = QIcon(str(ico_path))
        if not icon.isNull():
            return icon

    svg_path = _get_brand_asset_path(os.path.join("svg", "vano-app-icon.svg"))
    icon = QIcon()
    if svg_path.is_file():
        for sz in (16, 24, 32, 48, 64, 128, 256):
            icon.addPixmap(_render_svg_file_pixmap(svg_path, sz, sz))
    return icon


def get_app_icon_pixmap(size: int = 56) -> QPixmap:
    """Retorna o ícone principal oficial do VANO (Balanced Ribbon App Icon)."""
    svg_path = _get_brand_asset_path(os.path.join("svg", "vano-app-icon.svg"))
    if svg_path.is_file():
        return _render_svg_file_pixmap(svg_path, size, size)
    return QPixmap(size, size)


def get_app_symbol_pixmap(size: int = 56) -> QPixmap:
    """Retorna o símbolo oficial isolado do VANO (Balanced Ribbon sem fundo)."""
    svg_path = _get_brand_asset_path(os.path.join("svg", "vano-symbol.svg"))
    if svg_path.is_file():
        return _render_svg_file_pixmap(svg_path, size, size)
    return get_app_icon_pixmap(size)


def get_home_icon(color: str = "#64748B", size: int = 24, filled: bool = False) -> QIcon:
    if filled:
        svg = f"""
        <svg viewBox="0 0 24 24" fill="{color}" xmlns="http://www.w3.org/2000/svg">
          <path d="M12 3L3 10.5V20C3 20.55 3.45 21 4 21H9V15H15V21H20C20.55 21 21 20.55 21 20V10.5L12 3Z"/>
        </svg>
        """
    else:
        svg = f"""
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
          <path d="M3 10.5L12 3L21 10.5V20C21 20.55 20.55 21 20 21H15V15H9V21H4C3.45 21 3 20.55 3 20V10.5Z"/>
        </svg>
        """
    return _render_svg_icon(svg, size)


def get_settings_icon(color: str = "#64748B", size: int = 24) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <circle cx="12" cy="12" r="3.2"/>
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_info_icon(color: str = "#64748B", size: int = 24) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <circle cx="12" cy="12" r="9.5"/>
      <line x1="12" y1="16" x2="12" y2="11.5"/>
      <circle cx="12" cy="8" r="0.8" fill="{color}"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_link_icon(color: str = "#94A3B8", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
      <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_folder_icon(color: str = "#0078D7", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_folder_pixmap(color: str = "#0078D7", size: int = 18) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_document_icon(color: str = "#0078D7", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
      <polyline points="14 2 14 8 20 8"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_document_pixmap(color: str = "#0078D7", size: int = 18) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
      <polyline points="14 2 14 8 20 8"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_download_button_icon(color: str = "white", size: int = 20) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M12 3v12M12 15l-5-5M12 15l5-5"/>
      <path d="M5 20h14"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_sun_icon_pixmap(color: str = "#FFFFFF", size: int = 16) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <circle cx="12" cy="12" r="4.2"/>
      <path d="M12 2v2.5M12 19.5v2.5M4.93 4.93l1.8 1.8M17.27 17.27l1.8 1.8M2 12h2.5M19.5 12H22M6.73 17.27l-1.8 1.8M19.07 4.93l-1.8 1.8"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_moon_icon_pixmap(color: str = "#8A94A6", size: int = 16) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_chevron_down_pixmap(color: str = "#64748B", size: int = 12) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <polyline points="6 9 12 15 18 9"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_video_icon(color: str = "#0078D7", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <rect x="2" y="4" width="14" height="16" rx="2.5"/>
      <polygon points="16 10 21 6.5 21 17.5 16 14" fill="{color}"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_video_pixmap(color: str = "#0078D7", size: int = 18) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <rect x="2" y="4" width="14" height="16" rx="2.5"/>
      <polygon points="16 10 21 6.5 21 17.5 16 14" fill="{color}"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_audio_icon(color: str = "#0078D7", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M9 18V5l12-2v13"/>
      <circle cx="6" cy="18" r="3" fill="{color}"/>
      <circle cx="18" cy="16" r="3" fill="{color}"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_audio_pixmap(color: str = "#0078D7", size: int = 18) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M9 18V5l12-2v13"/>
      <circle cx="6" cy="18" r="3" fill="{color}"/>
      <circle cx="18" cy="16" r="3" fill="{color}"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_quality_icon(color: str = "#0078D7", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <line x1="4" y1="21" x2="4" y2="14"/>
      <line x1="4" y1="10" x2="4" y2="3"/>
      <line x1="12" y1="21" x2="12" y2="12"/>
      <line x1="12" y1="8" x2="12" y2="3"/>
      <line x1="20" y1="21" x2="20" y2="16"/>
      <line x1="20" y1="12" x2="20" y2="3"/>
      <line x1="1" y1="14" x2="7" y2="14"/>
      <line x1="9" y1="8" x2="15" y2="8"/>
      <line x1="17" y1="16" x2="23" y2="16"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_quality_pixmap(color: str = "#0078D7", size: int = 18) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <line x1="4" y1="21" x2="4" y2="14"/>
      <line x1="4" y1="10" x2="4" y2="3"/>
      <line x1="12" y1="21" x2="12" y2="12"/>
      <line x1="12" y1="8" x2="12" y2="3"/>
      <line x1="20" y1="21" x2="20" y2="16"/>
      <line x1="20" y1="12" x2="20" y2="3"/>
      <line x1="1" y1="14" x2="7" y2="14"/>
      <line x1="9" y1="8" x2="15" y2="8"/>
      <line x1="17" y1="16" x2="23" y2="16"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_upscale_icon(color: str = "#0078D7", size: int = 18) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <polyline points="15 3 21 3 21 9"/>
      <polyline points="9 21 3 21 3 15"/>
      <line x1="21" y1="3" x2="14" y2="10"/>
      <line x1="3" y1="21" x2="10" y2="14"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_upscale_pixmap(color: str = "#0078D7", size: int = 18) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <polyline points="15 3 21 3 21 9"/>
      <polyline points="9 21 3 21 3 15"/>
      <line x1="21" y1="3" x2="14" y2="10"/>
      <line x1="3" y1="21" x2="10" y2="14"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_warning_icon(color: str = "#D97706", size: int = 16) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
      <line x1="12" y1="9" x2="12" y2="13"/>
      <line x1="12" y1="17" x2="12.01" y2="17"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_warning_pixmap(color: str = "#D97706", size: int = 16) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
      <line x1="12" y1="9" x2="12" y2="13"/>
      <line x1="12" y1="17" x2="12.01" y2="17"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_sun_icon(color: str = "#64748B", size: int = 16) -> QIcon:
    return QIcon(get_sun_icon_pixmap(color=color, size=size))


def get_moon_icon(color: str = "#64748B", size: int = 16) -> QIcon:
    return QIcon(get_moon_icon_pixmap(color=color, size=size))


def get_refresh_icon(color: str = "#475569", size: int = 16) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <polyline points="23 4 23 10 17 10"/>
      <polyline points="1 20 1 14 7 14"/>
      <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_external_link_icon(color: str = "#475569", size: int = 16) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
      <polyline points="15 3 21 3 21 9"/>
      <line x1="10" y1="14" x2="21" y2="3"/>
    </svg>
    """
    return _render_svg_icon(svg, size)


def get_info_pixmap(color: str = "#64748B", size: int = 16) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <circle cx="12" cy="12" r="9.5"/>
      <line x1="12" y1="16" x2="12" y2="11.5"/>
      <circle cx="12" cy="8" r="0.8" fill="{color}"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_media_pixmap(color: str = "#2563EB", size: int = 20) -> QPixmap:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <rect x="2" y="4" width="20" height="16" rx="3"/>
      <polygon points="10 9 16 12 10 15 10 9" fill="{color}" stroke="none"/>
    </svg>
    """
    return _render_svg_pixmap(svg, size, size)


def get_globe_icon(color: str = "#475569", size: int = 16) -> QIcon:
    svg = f"""
    <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">
      <circle cx="12" cy="12" r="10"/>
      <line x1="2" y1="12" x2="22" y2="12"/>
      <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
    </svg>
    """
    return _render_svg_icon(svg, size)
