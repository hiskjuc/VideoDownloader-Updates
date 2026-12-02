from PySide6.QtCore import Qt, QCoreApplication, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea
)

from version import __version__, GITHUB_OWNER, GITHUB_REPO
from ui.icons import get_app_symbol_pixmap, get_external_link_icon, get_refresh_icon, get_document_icon
from ui.theme import get_theme_palette


def build_info_page(win) -> QWidget:
    """Constrói a página de informações do VANO com versão, créditos e links oficiais."""
    scroll = QScrollArea()
    scroll.setObjectName("pageScrollArea")
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setFrameShape(QFrame.NoFrame)

    page = QWidget()
    page_layout = QVBoxLayout(page)
    page_layout.setContentsMargins(0, 4, 4, 4)
    page_layout.setSpacing(0)

    card = QFrame()
    card.setObjectName("mainCard")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(22, 20, 22, 20)
    layout.setSpacing(14)

    palette = get_theme_palette(win.current_theme)

    # 1. Cabeçalho com Logo, Título VANO e Versão
    header_card = QFrame()
    header_card.setObjectName("subCard")
    header_card_layout = QHBoxLayout(header_card)
    header_card_layout.setContentsMargins(16, 14, 16, 14)
    header_card_layout.setSpacing(14)

    lbl_logo = QLabel()
    lbl_logo.setFixedSize(48, 48)
    lbl_logo.setPixmap(get_app_symbol_pixmap(48))
    header_card_layout.addWidget(lbl_logo)

    info_title_box = QVBoxLayout()
    info_title_box.setSpacing(2)
    win.lbl_info_app_name = QLabel("VANO")
    win.lbl_info_app_name.setObjectName("pageTitle")
    win.lbl_info_app_desc = QLabel(
        QCoreApplication.translate("MainWindow", "Baixe vídeos e áudios de múltiplos serviços com máxima facilidade.")
    )
    win.lbl_info_app_desc.setObjectName("pageSubtitle")
    win.lbl_info_app_desc.setWordWrap(True)
    info_title_box.addWidget(win.lbl_info_app_name)
    info_title_box.addWidget(win.lbl_info_app_desc)
    header_card_layout.addLayout(info_title_box, 1)

    win.badge_ver = QLabel(QCoreApplication.translate("MainWindow", "Versão {version}").format(version=__version__))
    win.badge_ver.setObjectName("versionBadge")
    win.badge_ver.setToolTip(QCoreApplication.translate("MainWindow", "Versão instalada do VANO"))
    header_card_layout.addWidget(win.badge_ver)

    layout.addWidget(header_card)

    # 2. Créditos essenciais
    sec_tech = QFrame()
    sec_tech.setObjectName("subCard")
    sec_tech_layout = QVBoxLayout(sec_tech)
    sec_tech_layout.setContentsMargins(16, 14, 16, 14)
    sec_tech_layout.setSpacing(8)

    win.lbl_tech_title = QLabel(QCoreApplication.translate("MainWindow", "Créditos e Ferramentas Integradas"))
    win.lbl_tech_title.setObjectName("settingSectionTitle")
    sec_tech_layout.addWidget(win.lbl_tech_title)

    win.lbl_tech_ytdlp_desc = QLabel(
        QCoreApplication.translate("MainWindow", "Mecanismo open-source para extração e download de mídias de alta fidelidade.")
    )
    win.lbl_tech_ffmpeg_desc = QLabel(
        QCoreApplication.translate("MainWindow", "Processamento, conversão e mesclagem de áudio e vídeo embutidos.")
    )
    for name, desc_lbl in [("yt-dlp", win.lbl_tech_ytdlp_desc), ("FFmpeg", win.lbl_tech_ffmpeg_desc)]:
        row = QHBoxLayout()
        row.setSpacing(8)
        lbl_name = QLabel(f"• <b>{name}</b>:")
        lbl_name.setTextFormat(Qt.RichText)
        desc_lbl.setObjectName("settingSectionDesc")
        desc_lbl.setWordWrap(True)
        row.addWidget(lbl_name)
        row.addWidget(desc_lbl, 1)
        sec_tech_layout.addLayout(row)

    layout.addWidget(sec_tech)

    # 3. Repositório GitHub e Atualizações
    sec_links = QFrame()
    sec_links.setObjectName("subCard")
    sec_links_layout = QVBoxLayout(sec_links)
    sec_links_layout.setContentsMargins(16, 14, 16, 14)
    sec_links_layout.setSpacing(8)

    win.lbl_links_title = QLabel(QCoreApplication.translate("MainWindow", "Projeto & Atualizações no GitHub"))
    win.lbl_links_title.setObjectName("settingSectionTitle")
    win.lbl_links_desc = QLabel(QCoreApplication.translate("MainWindow", "Código-fonte oficial, notas de versão e links de suporte."))
    win.lbl_links_desc.setObjectName("settingSectionDesc")
    sec_links_layout.addWidget(win.lbl_links_title)
    sec_links_layout.addWidget(win.lbl_links_desc)

    btn_row = QHBoxLayout()
    btn_row.setSpacing(10)

    win.btn_repo = QPushButton(QCoreApplication.translate("MainWindow", "Repositório no GitHub"))
    win.btn_repo.setObjectName("secondaryActionButton")
    win.btn_repo.setCursor(Qt.PointingHandCursor)
    win.btn_repo.setIcon(get_external_link_icon(palette["text_secondary"], 15))
    win.btn_repo.clicked.connect(
        lambda: QDesktopServices.openUrl(QUrl(f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}"))
    )

    win.btn_check_info = QPushButton(QCoreApplication.translate("MainWindow", "Verificar atualizações"))
    win.btn_check_info.setObjectName("secondaryActionButton")
    win.btn_check_info.setCursor(Qt.PointingHandCursor)
    win.btn_check_info.setIcon(get_refresh_icon(palette["text_secondary"], 15))
    win.btn_check_info.clicked.connect(lambda: win.verificar_atualizacao(silencioso=False))

    btn_row.addWidget(win.btn_repo)
    btn_row.addWidget(win.btn_check_info)
    btn_row.addStretch()

    sec_links_layout.addLayout(btn_row)
    layout.addWidget(sec_links)

    # 4. Licenças de terceiros
    sec_licenses = QFrame()
    sec_licenses.setObjectName("subCard")
    sec_licenses_layout = QHBoxLayout(sec_licenses)
    sec_licenses_layout.setContentsMargins(16, 14, 16, 14)
    sec_licenses_layout.setSpacing(12)

    lic_info = QVBoxLayout()
    lic_info.setSpacing(2)
    win.lbl_licenses_title = QLabel(QCoreApplication.translate("MainWindow", "Licenças de terceiros"))
    win.lbl_licenses_title.setObjectName("settingSectionTitle")
    win.lbl_licenses_desc = QLabel(
        QCoreApplication.translate(
            "MainWindow",
            "O VANO é licenciado sob GPL-3.0-only e utiliza componentes de terceiros com licenças próprias."
        )
    )
    win.lbl_licenses_desc.setObjectName("settingSectionDesc")
    win.lbl_licenses_desc.setWordWrap(True)
    lic_info.addWidget(win.lbl_licenses_title)
    lic_info.addWidget(win.lbl_licenses_desc)
    sec_licenses_layout.addLayout(lic_info, 1)

    win.btn_view_licenses = QPushButton(QCoreApplication.translate("MainWindow", "Ver licenças e avisos"))
    win.btn_view_licenses.setObjectName("secondaryActionButton")
    win.btn_view_licenses.setCursor(Qt.PointingHandCursor)
    win.btn_view_licenses.setIcon(get_document_icon(palette["text_secondary"], 15))
    win.btn_view_licenses.clicked.connect(win.abrir_dialogo_licencas)
    sec_licenses_layout.addWidget(win.btn_view_licenses)

    layout.addWidget(sec_licenses)
    layout.addStretch()

    page_layout.addWidget(card)
    page_layout.addStretch()
    scroll.setWidget(page)
    return scroll
