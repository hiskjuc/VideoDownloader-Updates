import pathlib
from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QProgressBar, QComboBox, QCheckBox,
    QFrame, QSizePolicy, QScrollArea
)

from ui.icons import (
    get_link_icon, get_folder_icon, get_folder_pixmap,
    get_document_pixmap, get_download_button_icon,
    get_video_icon, get_audio_icon, get_quality_pixmap,
    get_audio_pixmap, get_warning_pixmap, get_info_pixmap
)
from ui.theme import get_theme_palette
from ui.widgets import MediaPreviewCard


def build_home_page(win) -> QWidget:
    """Constrói a página principal de download do VANO preservando todos os controles e estados."""
    scroll = QScrollArea()
    scroll.setObjectName("pageScrollArea")
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setFrameShape(QFrame.NoFrame)

    page = QWidget()
    page_layout = QVBoxLayout(page)
    page_layout.setContentsMargins(0, 4, 4, 4)
    page_layout.setSpacing(0)

    win.main_card = QFrame()
    win.main_card.setObjectName("mainCard")
    card_layout = QVBoxLayout(win.main_card)
    card_layout.setContentsMargins(20, 18, 20, 18)
    card_layout.setSpacing(12)

    palette = get_theme_palette(win.current_theme)

    # 1. Campo de URL em destaque
    win.lbl_url = QLabel(QCoreApplication.translate("MainWindow", "URL do vídeo"))
    win.lbl_url.setObjectName("fieldLabel")
    card_layout.addWidget(win.lbl_url)

    win.input_url = QLineEdit()
    win.input_url.setObjectName("urlInput")
    win.input_url.setPlaceholderText(QCoreApplication.translate("MainWindow", "Cole aqui o link do vídeo..."))
    win.input_url.textChanged.connect(win._on_url_text_changed)
    win.action_link_icon = win.input_url.addAction(
        get_link_icon(palette["text_muted"], 18),
        QLineEdit.LeadingPosition
    )
    card_layout.addWidget(win.input_url)

    # Cartão discreto de mídia identificada (título original, plataforma e duração)
    win.media_preview_card = MediaPreviewCard(win.current_theme, win)
    card_layout.addWidget(win.media_preview_card)

    # 2. Seletor Segmentado de Modo (Vídeo / Somente Áudio)
    mode_row = QHBoxLayout()
    mode_row.setContentsMargins(0, 0, 0, 0)
    mode_row.setSpacing(8)

    mode_container = QFrame()
    mode_container.setObjectName("modeSelectorContainer")
    mode_layout = QHBoxLayout(mode_container)
    mode_layout.setContentsMargins(4, 4, 4, 4)
    mode_layout.setSpacing(4)

    is_video = (win.current_mode == "video")

    win.btn_mode_video = QPushButton(QCoreApplication.translate("MainWindow", "  Vídeo"))
    win.btn_mode_video.setProperty("class", "modeButton")
    win.btn_mode_video.setProperty("active", "true" if is_video else "false")
    win.btn_mode_video.setCursor(Qt.PointingHandCursor)
    win.btn_mode_video.setIcon(get_video_icon("white" if is_video else palette["text_secondary"], 16))
    win.btn_mode_video.clicked.connect(lambda: win.set_mode("video"))

    win.btn_mode_audio = QPushButton(QCoreApplication.translate("MainWindow", "  Somente Áudio"))
    win.btn_mode_audio.setProperty("class", "modeButton")
    win.btn_mode_audio.setProperty("active", "false" if is_video else "true")
    win.btn_mode_audio.setCursor(Qt.PointingHandCursor)
    win.btn_mode_audio.setIcon(get_audio_icon("white" if not is_video else palette["text_secondary"], 16))
    win.btn_mode_audio.clicked.connect(lambda: win.set_mode("audio"))

    mode_layout.addWidget(win.btn_mode_video)
    mode_layout.addWidget(win.btn_mode_audio)
    mode_row.addWidget(mode_container)
    mode_row.addStretch()
    card_layout.addLayout(mode_row)

    # 3. Subcartões de Pasta, Formato e Qualidade
    middle_row = QHBoxLayout()
    middle_row.setSpacing(12)

    # Subcartão: Pasta de destino
    subcard_pasta = QFrame()
    subcard_pasta.setObjectName("subCard")
    subcard_pasta_layout = QVBoxLayout(subcard_pasta)
    subcard_pasta_layout.setContentsMargins(14, 12, 14, 12)
    subcard_pasta_layout.setSpacing(8)

    lbl_pasta_header = QHBoxLayout()
    lbl_pasta_header.setSpacing(6)
    win.lbl_pasta_icon = QLabel()
    win.lbl_pasta_icon.setFixedSize(16, 16)
    win.lbl_pasta_icon.setPixmap(get_folder_pixmap(palette["text_secondary"], 16))
    win.lbl_pasta = QLabel(QCoreApplication.translate("MainWindow", "Pasta de destino"))
    win.lbl_pasta.setObjectName("subCardLabel")
    lbl_pasta_header.addWidget(win.lbl_pasta_icon)
    lbl_pasta_header.addWidget(win.lbl_pasta)
    lbl_pasta_header.addStretch()
    subcard_pasta_layout.addLayout(lbl_pasta_header)

    pasta_input_row = QHBoxLayout()
    pasta_input_row.setSpacing(8)

    win.input_pasta = QLineEdit()
    win.input_pasta.setObjectName("folderInput")
    pasta_salva = win.settings.value("download_folder", "")
    pasta_padrao = pathlib.Path.home() / "Downloads" / "VideoDownloader"
    if pasta_salva and pathlib.Path(pasta_salva).exists():
        win.input_pasta.setText(pasta_salva)
    else:
        win.input_pasta.setText(str(pasta_padrao))

    win.btn_escolher = QPushButton()
    win.btn_escolher.setObjectName("btnBrowse")
    win.btn_escolher.setCursor(Qt.PointingHandCursor)
    win.btn_escolher.setFixedSize(36, 32)
    win.btn_escolher.setIcon(get_folder_icon(palette["accent_blue"], 18))
    win.btn_escolher.setToolTip(QCoreApplication.translate("MainWindow", "Selecionar pasta de destino"))
    win.btn_escolher.clicked.connect(win.escolher_pasta)

    pasta_input_row.addWidget(win.input_pasta, 1)
    pasta_input_row.addWidget(win.btn_escolher)
    subcard_pasta_layout.addLayout(pasta_input_row)
    middle_row.addWidget(subcard_pasta, 1)

    # Subcartão: Formato de saída
    subcard_formato = QFrame()
    subcard_formato.setObjectName("subCard")
    subcard_formato_layout = QVBoxLayout(subcard_formato)
    subcard_formato_layout.setContentsMargins(14, 12, 14, 12)
    subcard_formato_layout.setSpacing(8)

    lbl_formato_header = QHBoxLayout()
    lbl_formato_header.setSpacing(6)
    win.lbl_formato_icon = QLabel()
    win.lbl_formato_icon.setFixedSize(16, 16)
    win.lbl_formato_icon.setPixmap(get_document_pixmap(palette["text_secondary"], 16))
    win.lbl_formato = QLabel(QCoreApplication.translate("MainWindow", "Formato de saída"))
    win.lbl_formato.setObjectName("subCardLabel")
    lbl_formato_header.addWidget(win.lbl_formato_icon)
    lbl_formato_header.addWidget(win.lbl_formato)
    lbl_formato_header.addStretch()
    subcard_formato_layout.addLayout(lbl_formato_header)

    win.combo_formato = QComboBox()
    win.combo_formato.setObjectName("formatCombo")
    win.combo_formato.setCursor(Qt.PointingHandCursor)
    win._popular_formatos()
    win.combo_formato.currentIndexChanged.connect(win._salvar_formato_escolhido)

    subcard_formato_layout.addWidget(win.combo_formato)
    middle_row.addWidget(subcard_formato, 1)

    # Subcartão: Qualidade (oculto até análise de URL válida)
    win.subcard_qualidade = QFrame()
    win.subcard_qualidade.setObjectName("subCard")
    subcard_qualidade_layout = QVBoxLayout(win.subcard_qualidade)
    subcard_qualidade_layout.setContentsMargins(14, 12, 14, 12)
    subcard_qualidade_layout.setSpacing(8)

    lbl_qualidade_header = QHBoxLayout()
    lbl_qualidade_header.setSpacing(6)
    win.lbl_qualidade_icon = QLabel()
    win.lbl_qualidade_icon.setFixedSize(16, 16)
    qual_icon_pixmap = (
        get_quality_pixmap(palette["text_secondary"], 16)
        if win.current_mode == "video"
        else get_audio_pixmap(palette["text_secondary"], 16)
    )
    win.lbl_qualidade_icon.setPixmap(qual_icon_pixmap)
    win.lbl_qualidade = QLabel(
        QCoreApplication.translate("MainWindow", "Resolução") if win.current_mode == "video" else QCoreApplication.translate("MainWindow", "Qualidade do áudio")
    )
    win.lbl_qualidade.setObjectName("subCardLabel")
    lbl_qualidade_header.addWidget(win.lbl_qualidade_icon)
    lbl_qualidade_header.addWidget(win.lbl_qualidade)
    lbl_qualidade_header.addStretch()
    subcard_qualidade_layout.addLayout(lbl_qualidade_header)

    win.combo_qualidade = QComboBox()
    win.combo_qualidade.setObjectName("qualityCombo")
    win.combo_qualidade.setCursor(Qt.PointingHandCursor)
    win._popular_qualidades()

    subcard_qualidade_layout.addWidget(win.combo_qualidade)
    middle_row.addWidget(win.subcard_qualidade, 1)
    win.subcard_qualidade.hide()

    card_layout.addLayout(middle_row)

    # 4. Painel de Upscaling (FFmpeg Lanczos) + Aviso integrado
    win.container_upscaling = QFrame()
    win.container_upscaling.setObjectName("upscaleContainer")
    win.container_upscaling.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
    upscale_main_layout = QVBoxLayout(win.container_upscaling)
    upscale_main_layout.setContentsMargins(12, 8, 12, 8)
    upscale_main_layout.setSpacing(6)

    controls_row = QHBoxLayout()
    controls_row.setContentsMargins(0, 0, 0, 0)
    controls_row.setSpacing(10)

    win.chk_upscaling = QCheckBox(QCoreApplication.translate("MainWindow", "Melhorar resolução (Upscaling)"))
    win.chk_upscaling.setObjectName("upscaleCheckBox")
    win.chk_upscaling.setCursor(Qt.PointingHandCursor)
    win.chk_upscaling.setChecked(False)
    win.chk_upscaling.toggled.connect(win._on_upscale_toggled)

    win.lbl_upscale_arrow = QLabel("→")
    win.lbl_upscale_arrow.setObjectName("upscaleArrowLabel")

    win.combo_upscaling = QComboBox()
    win.combo_upscaling.setObjectName("upscaleCombo")
    win.combo_upscaling.setCursor(Qt.PointingHandCursor)
    win.combo_upscaling.setEnabled(False)

    win.lbl_upscale_info = QLabel()
    win.lbl_upscale_info.setObjectName("upscaleInfoLabel")
    win.lbl_upscale_info.setFixedSize(20, 20)
    win.lbl_upscale_info.setAlignment(Qt.AlignCenter)
    win.lbl_upscale_info.setPixmap(get_info_pixmap(palette["text_muted"], 15))
    win.lbl_upscale_info.setCursor(Qt.WhatsThisCursor)
    win.lbl_upscale_info.setToolTip(
        QCoreApplication.translate("MainWindow",
            "O upscaling convencional aumenta a resolução utilizando o algoritmo Lanczos do FFmpeg.\n"
            "Ele redimensiona a imagem preservando proporções para telas maiores, mas não recupera\n"
            "detalhes que não foram capturados na gravação original."
        )
    )

    controls_row.addWidget(win.chk_upscaling)
    controls_row.addWidget(win.lbl_upscale_arrow)
    controls_row.addWidget(win.combo_upscaling)
    controls_row.addWidget(win.lbl_upscale_info)
    controls_row.addStretch()
    upscale_main_layout.addLayout(controls_row)

    win.box_upscale_warning = QFrame()
    win.box_upscale_warning.setObjectName("upscaleWarningBox")
    win.box_upscale_warning.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
    warning_box_layout = QHBoxLayout(win.box_upscale_warning)
    warning_box_layout.setContentsMargins(10, 8, 10, 8)
    warning_box_layout.setSpacing(8)

    win.lbl_warning_icon = QLabel()
    win.lbl_warning_icon.setPixmap(get_warning_pixmap(palette.get("warning_icon", "#D97706"), 16))
    win.lbl_warning_icon.setFixedWidth(18)
    win.lbl_warning_icon.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
    warning_box_layout.addWidget(win.lbl_warning_icon)

    text_layout = QVBoxLayout()
    text_layout.setContentsMargins(0, 0, 0, 0)
    text_layout.setSpacing(2)

    win.lbl_warning_title = QLabel(QCoreApplication.translate("MainWindow", "Atenção: processamento intenso"))
    win.lbl_warning_title.setObjectName("upscaleWarningTitle")
    text_layout.addWidget(win.lbl_warning_title)

    win.lbl_warning_body = QLabel(
        QCoreApplication.translate("MainWindow",
            "O upscaling pode consumir bastante CPU, aumentar a temperatura do computador e "
            "reduzir o desempenho de outros aplicativos. Em computadores mais modestos, vídeos "
            "longos ou resoluções elevadas podem exigir bastante tempo de processamento."
        )
    )
    win.lbl_warning_body.setObjectName("upscaleWarningBody")
    win.lbl_warning_body.setWordWrap(True)
    text_layout.addWidget(win.lbl_warning_body)

    warning_box_layout.addLayout(text_layout)
    upscale_main_layout.addWidget(win.box_upscale_warning)
    win.box_upscale_warning.hide()

    card_layout.addWidget(win.container_upscaling)
    win.container_upscaling.hide()

    # 5. Botão Principal BAIXAR
    win.btn_baixar = QPushButton(QCoreApplication.translate("MainWindow", "Baixar"))
    win.btn_baixar.setObjectName("primaryButton")
    win.btn_baixar.setProperty("state", "ready")
    win.btn_baixar.setCursor(Qt.PointingHandCursor)
    win.btn_baixar.setFixedHeight(44)
    win.btn_baixar.setIcon(get_download_button_icon("white", 18))
    win.btn_baixar.clicked.connect(win.acao_botao_principal)
    card_layout.addWidget(win.btn_baixar)

    # 6. Painel de Status e Progresso
    status_row = QHBoxLayout()
    status_row.setSpacing(12)

    win.lbl_status = QLabel(QCoreApplication.translate("MainWindow", "● Pronto para baixar"))
    win.lbl_status.setObjectName("statusLabel")
    status_row.addWidget(win.lbl_status)

    win.progress_bar = QProgressBar()
    win.progress_bar.setObjectName("progressBar")
    win.progress_bar.setRange(0, 100)
    win.progress_bar.setValue(0)
    win.progress_bar.setTextVisible(False)
    win.progress_bar.setFixedHeight(8)
    status_row.addWidget(win.progress_bar, 1)

    win.lbl_percent = QLabel("0%")
    win.lbl_percent.setObjectName("percentLabel")
    status_row.addWidget(win.lbl_percent)

    card_layout.addLayout(status_row)

    win.lbl_stats = QLabel("")
    win.lbl_stats.setObjectName("statsLabel")
    win.lbl_stats.hide()
    card_layout.addWidget(win.lbl_stats)

    page_layout.addWidget(win.main_card)
    page_layout.addStretch()

    scroll.setWidget(page)
    return scroll
