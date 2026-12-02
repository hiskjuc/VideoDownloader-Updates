from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QScrollArea
)

from ui.icons import get_sun_icon, get_moon_icon, get_refresh_icon
from ui.theme import get_theme_palette


def build_settings_page(win) -> QWidget:
    """Constrói a página de configurações com layout em seções e ícones SVG."""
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

    win.lbl_settings_title = QLabel(QCoreApplication.translate("MainWindow", "Configurações"))
    win.lbl_settings_title.setObjectName("pageTitle")
    win.lbl_settings_subtitle = QLabel(
        QCoreApplication.translate("MainWindow", "Personalize as preferências de aparência, idioma, download e autenticação.")
    )
    win.lbl_settings_subtitle.setObjectName("pageSubtitle")
    win.lbl_settings_subtitle.setWordWrap(True)
    layout.addWidget(win.lbl_settings_title)
    layout.addWidget(win.lbl_settings_subtitle)

    # Seção 1: Aparência e Tema
    sec_tema = QFrame()
    sec_tema.setObjectName("subCard")
    sec_tema_layout = QHBoxLayout(sec_tema)
    sec_tema_layout.setContentsMargins(16, 14, 16, 14)
    sec_tema_layout.setSpacing(12)

    tema_info = QVBoxLayout()
    tema_info.setSpacing(2)
    win.lbl_theme_title = QLabel(QCoreApplication.translate("MainWindow", "Tema do aplicativo"))
    win.lbl_theme_title.setObjectName("settingSectionTitle")
    win.lbl_theme_desc = QLabel(QCoreApplication.translate("MainWindow", "Alterne entre os modos Claro e Escuro."))
    win.lbl_theme_desc.setObjectName("settingSectionDesc")
    win.lbl_theme_desc.setWordWrap(True)
    tema_info.addWidget(win.lbl_theme_title)
    tema_info.addWidget(win.lbl_theme_desc)
    sec_tema_layout.addLayout(tema_info, 1)

    tema_btn_row = QHBoxLayout()
    tema_btn_row.setSpacing(8)
    win.btn_tema_claro = QPushButton(QCoreApplication.translate("MainWindow", "Modo Claro"))
    win.btn_tema_claro.setObjectName("secondaryActionButton")
    win.btn_tema_claro.setCursor(Qt.PointingHandCursor)
    win.btn_tema_claro.setIcon(get_sun_icon(palette["text_secondary"], 15))
    win.btn_tema_claro.clicked.connect(lambda: win.set_theme("light"))

    win.btn_tema_escuro = QPushButton(QCoreApplication.translate("MainWindow", "Modo Escuro"))
    win.btn_tema_escuro.setObjectName("secondaryActionButton")
    win.btn_tema_escuro.setCursor(Qt.PointingHandCursor)
    win.btn_tema_escuro.setIcon(get_moon_icon(palette["text_secondary"], 15))
    win.btn_tema_escuro.clicked.connect(lambda: win.set_theme("dark"))

    tema_btn_row.addWidget(win.btn_tema_claro)
    tema_btn_row.addWidget(win.btn_tema_escuro)
    sec_tema_layout.addLayout(tema_btn_row)
    layout.addWidget(sec_tema)

    # Seção 1B: Idioma do aplicativo
    sec_idioma = QFrame()
    sec_idioma.setObjectName("subCard")
    sec_idioma_layout = QHBoxLayout(sec_idioma)
    sec_idioma_layout.setContentsMargins(16, 14, 16, 14)
    sec_idioma_layout.setSpacing(12)

    idioma_info = QVBoxLayout()
    idioma_info.setSpacing(2)
    win.lbl_lang_title = QLabel(QCoreApplication.translate("MainWindow", "Idioma"))
    win.lbl_lang_title.setObjectName("settingSectionTitle")
    win.lbl_lang_desc = QLabel(QCoreApplication.translate("MainWindow", "Escolha o idioma da interface ou siga o idioma do sistema."))
    win.lbl_lang_desc.setObjectName("settingSectionDesc")
    win.lbl_lang_desc.setWordWrap(True)
    idioma_info.addWidget(win.lbl_lang_title)
    idioma_info.addWidget(win.lbl_lang_desc)
    sec_idioma_layout.addLayout(idioma_info, 1)

    win.combo_language = QComboBox()
    win.combo_language.setObjectName("formatCombo")
    win.combo_language.setMinimumWidth(230)
    win._popular_idiomas()
    win.combo_language.currentIndexChanged.connect(win._on_language_changed)

    sec_idioma_layout.addWidget(win.combo_language)
    layout.addWidget(sec_idioma)

    # Seção 2: Cookies e Navegador
    sec_cookies = QFrame()
    sec_cookies.setObjectName("subCard")
    sec_cookies_layout = QHBoxLayout(sec_cookies)
    sec_cookies_layout.setContentsMargins(16, 14, 16, 14)
    sec_cookies_layout.setSpacing(12)

    cookie_info = QVBoxLayout()
    cookie_info.setSpacing(2)
    win.lbl_cookie_title = QLabel(QCoreApplication.translate("MainWindow", "Navegador para cookies"))
    win.lbl_cookie_title.setObjectName("settingSectionTitle")
    win.lbl_cookie_desc = QLabel(QCoreApplication.translate("MainWindow", "Sessão utilizada para baixar mídias restritas."))
    win.lbl_cookie_desc.setObjectName("settingSectionDesc")
    win.lbl_cookie_desc.setWordWrap(True)
    cookie_info.addWidget(win.lbl_cookie_title)
    cookie_info.addWidget(win.lbl_cookie_desc)
    sec_cookies_layout.addLayout(cookie_info, 1)

    win.combo_browser = QComboBox()
    win.combo_browser.setObjectName("formatCombo")
    win.combo_browser.setMinimumWidth(230)
    win._popular_navegadores()
    win.combo_browser.currentIndexChanged.connect(win._salvar_navegador_preferido)

    sec_cookies_layout.addWidget(win.combo_browser)
    layout.addWidget(sec_cookies)

    # Seção 3: Atualizações
    sec_updates = QFrame()
    sec_updates.setObjectName("subCard")
    sec_updates_layout = QHBoxLayout(sec_updates)
    sec_updates_layout.setContentsMargins(16, 14, 16, 14)
    sec_updates_layout.setSpacing(12)

    update_info = QVBoxLayout()
    update_info.setSpacing(2)
    win.lbl_update_title = QLabel(QCoreApplication.translate("MainWindow", "Atualizações do sistema"))
    win.lbl_update_title.setObjectName("settingSectionTitle")
    win.lbl_update_desc = QLabel(QCoreApplication.translate("MainWindow", "Verificação automática ativa a cada inicialização."))
    win.lbl_update_desc.setObjectName("settingSectionDesc")
    win.lbl_update_desc.setWordWrap(True)
    update_info.addWidget(win.lbl_update_title)
    update_info.addWidget(win.lbl_update_desc)
    sec_updates_layout.addLayout(update_info, 1)

    win.btn_verificar_settings = QPushButton(QCoreApplication.translate("MainWindow", "Verificar agora"))
    win.btn_verificar_settings.setObjectName("secondaryActionButton")
    win.btn_verificar_settings.setCursor(Qt.PointingHandCursor)
    win.btn_verificar_settings.setIcon(get_refresh_icon(palette["text_secondary"], 15))
    win.btn_verificar_settings.clicked.connect(lambda: win.verificar_atualizacao(silencioso=False))
    sec_updates_layout.addWidget(win.btn_verificar_settings)

    layout.addWidget(sec_updates)
    layout.addStretch()

    page_layout.addWidget(card)
    page_layout.addStretch()
    scroll.setWidget(page)
    return scroll
