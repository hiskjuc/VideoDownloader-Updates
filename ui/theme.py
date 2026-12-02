"""
Definições de temas (Light Mode e Dark Mode) do Design System VANO.
Contém paleta de cores em camadas, tokens semânticos e QSS unificado.
"""

LIGHT_PALETTE = {
    "window_bg": "#F6F8FB",
    "sidebar_bg": "#FFFFFF",
    "sidebar_border": "#E2E8F0",
    "card_bg": "#FFFFFF",
    "card_border": "#E2E8F0",
    "subcard_bg": "#F8FAFC",
    "subcard_border": "#E2E8F0",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#94A3B8",
    "input_bg": "#FFFFFF",
    "input_border": "#CBD5E1",
    "input_focus_border": "#7C3AED",
    "accent_blue": "#7C3AED",
    "accent_blue_hover": "#6D28D9",
    "accent_blue_pressed": "#5B21B6",
    "accent_blue_disabled": "#C4B5FD",
    "accent_soft_bg": "#F5F3FF",
    "accent_soft_border": "#DDD6FE",
    "progress_groove": "#E2E8F0",
    "progress_chunk": "#7C3AED",
    "status_dot_normal": "#7C3AED",
    "status_dot_success": "#10B981",
    "status_dot_error": "#DC2626",
    "status_dot_warning": "#D97706",
    "button_cancel": "#DC2626",
    "button_cancel_hover": "#B91C1C",
    "nav_active_bg": "#7C3AED",
    "nav_hover_bg": "#EEF2F7",
    "nav_icon_inactive": "#64748B",
    "nav_icon_active": "#FFFFFF",
    "warning_box_bg": "#FFFBEB",
    "warning_box_border": "#FDE68A",
    "warning_title": "#92400E",
    "warning_text": "#78350F",
    "warning_icon": "#D97706",
}

DARK_PALETTE = {
    "window_bg": "#0B0E14",
    "sidebar_bg": "#10141C",
    "sidebar_border": "#242B38",
    "card_bg": "#141923",
    "card_border": "#242B38",
    "subcard_bg": "#1A202C",
    "subcard_border": "#242B38",
    "text_primary": "#F1F5F9",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "input_bg": "#0F131B",
    "input_border": "#333C4D",
    "input_focus_border": "#A78BFA",
    "accent_blue": "#7C3AED",
    "accent_blue_hover": "#6D28D9",
    "accent_blue_pressed": "#5B21B6",
    "accent_blue_disabled": "#3B276B",
    "accent_soft_bg": "rgba(124, 58, 237, 0.14)",
    "accent_soft_border": "rgba(167, 139, 250, 0.32)",
    "progress_groove": "#242B38",
    "progress_chunk": "#7C3AED",
    "status_dot_normal": "#A78BFA",
    "status_dot_success": "#34D399",
    "status_dot_error": "#F87171",
    "status_dot_warning": "#FBBF24",
    "button_cancel": "#EF4444",
    "button_cancel_hover": "#DC2626",
    "nav_active_bg": "#7C3AED",
    "nav_hover_bg": "#222938",
    "nav_icon_inactive": "#94A3B8",
    "nav_icon_active": "#FFFFFF",
    "warning_box_bg": "rgba(245, 158, 11, 0.10)",
    "warning_box_border": "rgba(245, 158, 11, 0.28)",
    "warning_title": "#FBBF24",
    "warning_text": "#CBD5E1",
    "warning_icon": "#F59E0B",
}


def get_theme_palette(theme: str) -> dict:
    if theme == "dark":
        return DARK_PALETTE
    return LIGHT_PALETTE


def get_theme_stylesheet(theme: str) -> str:
    p = get_theme_palette(theme)

    return f"""
    QWidget {{
        font-family: "Segoe UI Variable", "Segoe UI", "Inter", -apple-system, BlinkMacSystemFont, Arial, sans-serif;
        color: {p["text_primary"]};
        outline: none;
    }}

    /* Janela principal e scroll */
    #mainWindowWidget {{
        background-color: {p["window_bg"]};
    }}
    QScrollArea#pageScrollArea {{
        background-color: transparent;
        border: none;
    }}
    QScrollArea#pageScrollArea > QWidget > QWidget {{
        background-color: transparent;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {p["input_border"]};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    /* Barra lateral */
    #sidebarContainer {{
        background-color: {p["sidebar_bg"]};
        border-right: 1px solid {p["sidebar_border"]};
    }}

    /* Botões da barra lateral */
    QPushButton.navButton {{
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 12px;
        padding: 0px;
    }}
    QPushButton.navButton:hover {{
        background-color: {p["nav_hover_bg"]};
    }}
    QPushButton.navButton[active="true"] {{
        background-color: {p["nav_active_bg"]};
    }}

    /* Cartão principal da área central */
    #mainCard {{
        background-color: {p["card_bg"]};
        border: 1px solid {p["card_border"]};
        border-radius: 16px;
    }}

    /* Subcartões para Pasta, Formato, Qualidade e Configurações */
    #subCard {{
        background-color: {p["subcard_bg"]};
        border: 1px solid {p["subcard_border"]};
        border-radius: 12px;
    }}

    /* Cartão de mídia identificada */
    #mediaPreviewCard {{
        background-color: {p["accent_soft_bg"]};
        border: 1px solid {p["accent_soft_border"]};
        border-radius: 10px;
    }}
    #mediaPreviewTitle {{
        font-size: 13px;
        font-weight: 600;
        color: {p["text_primary"]};
    }}
    #mediaPreviewMeta {{
        font-size: 11px;
        font-weight: 500;
        color: {p["text_secondary"]};
    }}

    /* Tipografia de Título e Subtítulo */
    #headerTitle {{
        font-size: 21px;
        font-weight: 700;
        color: {p["text_primary"]};
        letter-spacing: -0.3px;
    }}
    #headerSubtitle {{
        font-size: 13px;
        color: {p["text_secondary"]};
        margin-top: 1px;
    }}

    /* Rótulos dos campos */
    #fieldLabel {{
        font-size: 13px;
        font-weight: 600;
        color: {p["text_primary"]};
    }}
    #subCardLabel {{
        font-size: 12px;
        font-weight: 600;
        color: {p["text_secondary"]};
    }}

    /* Campo de URL em destaque */
    #urlInput {{
        background-color: {p["input_bg"]};
        border: 1px solid {p["input_border"]};
        border-radius: 10px;
        padding: 11px 14px;
        font-size: 13px;
        color: {p["text_primary"]};
        selection-background-color: {p["accent_blue"]};
        selection-color: #FFFFFF;
    }}
    #urlInput:hover {{
        border-color: {p["text_muted"]};
    }}
    #urlInput:focus {{
        border: 1.5px solid {p["input_focus_border"]};
    }}

    /* Campo de pasta */
    #folderInput {{
        background-color: {p["input_bg"]};
        border: 1px solid {p["input_border"]};
        border-radius: 8px;
        padding: 7px 10px;
        font-size: 12px;
        color: {p["text_primary"]};
    }}
    #folderInput:focus {{
        border: 1.5px solid {p["input_focus_border"]};
    }}

    /* Botão de escolher pasta */
    #btnBrowse {{
        background-color: {p["card_bg"]};
        border: 1px solid {p["input_border"]};
        border-radius: 8px;
        padding: 6px;
    }}
    #btnBrowse:hover {{
        background-color: {p["nav_hover_bg"]};
        border-color: {p["input_focus_border"]};
    }}

    /* Combobox de Formato e Qualidade */
    #formatCombo, #qualityCombo {{
        background-color: {p["input_bg"]};
        border: 1px solid {p["input_border"]};
        border-radius: 8px;
        padding: 6px 12px;
        min-height: 22px;
        font-size: 12px;
        color: {p["text_primary"]};
    }}
    #formatCombo:focus, #qualityCombo:focus {{
        border: 1.5px solid {p["input_focus_border"]};
    }}
    #formatCombo:disabled, #qualityCombo:disabled {{
        background-color: {p["subcard_bg"]};
        color: {p["text_muted"]};
    }}
    #formatCombo::drop-down, #qualityCombo::drop-down {{
        border: none;
        width: 24px;
        subcontrol-origin: padding;
        subcontrol-position: top right;
    }}
    #formatCombo QAbstractItemView, #qualityCombo QAbstractItemView {{
        background-color: {p["card_bg"]};
        border: 1px solid {p["card_border"]};
        border-radius: 8px;
        padding: 4px;
        color: {p["text_primary"]};
        selection-background-color: {p["accent_blue"]};
        selection-color: #FFFFFF;
        outline: 0px;
    }}

    /* Botão Principal BAIXAR / CANCELAR */
    #primaryButton {{
        background-color: {p["accent_blue"]};
        border: none;
        border-radius: 10px;
        padding: 12px 24px;
        color: #FFFFFF;
        font-size: 14px;
        font-weight: 700;
        letter-spacing: 0.3px;
    }}
    #primaryButton:hover {{
        background-color: {p["accent_blue_hover"]};
    }}
    #primaryButton:pressed {{
        background-color: {p["accent_blue_pressed"]};
    }}
    #primaryButton:disabled {{
        background-color: {p["accent_blue_disabled"]};
        color: {p["text_muted"]};
    }}
    #primaryButton[state="cancel"] {{
        background-color: {p["button_cancel"]};
        color: #FFFFFF;
    }}
    #primaryButton[state="cancel"]:hover {{
        background-color: {p["button_cancel_hover"]};
    }}

    /* Área inferior de status */
    #statusLabel {{
        font-size: 12px;
        font-weight: 500;
        color: {p["text_secondary"]};
    }}
    #percentLabel {{
        font-size: 12px;
        font-weight: 700;
        color: {p["text_secondary"]};
    }}
    #statsLabel {{
        font-size: 11px;
        color: {p["text_muted"]};
    }}

    /* Barra de progresso horizontal */
    QProgressBar#progressBar {{
        border: none;
        border-radius: 4px;
        background-color: {p["progress_groove"]};
        height: 8px;
        text-align: center;
    }}
    QProgressBar#progressBar::chunk {{
        background-color: {p["progress_chunk"]};
        border-radius: 4px;
    }}

    /* Telas de Configurações e Informações */
    #pageTitle {{
        font-size: 18px;
        font-weight: 700;
        color: {p["text_primary"]};
    }}
    #pageSubtitle {{
        font-size: 12px;
        color: {p["text_secondary"]};
        margin-bottom: 6px;
    }}
    #settingSectionTitle {{
        font-size: 13px;
        font-weight: 600;
        color: {p["text_primary"]};
        margin-bottom: 2px;
    }}
    #settingSectionDesc {{
        font-size: 12px;
        color: {p["text_secondary"]};
    }}
    QPushButton#secondaryActionButton {{
        background-color: {p["card_bg"]};
        border: 1px solid {p["card_border"]};
        border-radius: 8px;
        padding: 8px 14px;
        color: {p["text_primary"]};
        font-size: 12px;
        font-weight: 600;
        min-height: 18px;
    }}
    QPushButton#secondaryActionButton:hover {{
        background-color: {p["nav_hover_bg"]};
        border-color: {p["accent_blue"]};
    }}
    QPushButton#secondaryActionButton[active="true"] {{
        background-color: {p["accent_blue"]};
        color: #FFFFFF;
        border-color: {p["accent_blue"]};
    }}

    /* Seletor Segmentado de Modo (Vídeo / Somente Áudio) */
    #modeSelectorContainer {{
        background-color: {p["subcard_bg"]};
        border: 1px solid {p["subcard_border"]};
        border-radius: 10px;
        padding: 3px;
    }}
    QPushButton.modeButton {{
        background-color: transparent;
        color: {p["text_secondary"]};
        border: none;
        border-radius: 7px;
        font-size: 12px;
        font-weight: 600;
        padding: 6px 16px;
        min-height: 18px;
    }}
    QPushButton.modeButton:hover {{
        color: {p["text_primary"]};
        background-color: {p["card_bg"]};
    }}
    QPushButton.modeButton[active="true"] {{
        background-color: {p["accent_blue"]};
        color: #FFFFFF;
    }}
    QPushButton.modeButton[active="true"]:hover {{
        background-color: {p["accent_blue_hover"]};
    }}

    /* Painel e Controles de Upscaling (FFmpeg Lanczos) */
    #upscaleContainer {{
        background-color: {p["subcard_bg"]};
        border: 1px solid {p["subcard_border"]};
        border-radius: 10px;
        padding: 8px 12px;
    }}
    QCheckBox#upscaleCheckBox {{
        font-size: 12px;
        font-weight: 600;
        color: {p["text_primary"]};
        spacing: 8px;
    }}
    QCheckBox#upscaleCheckBox::indicator {{
        width: 16px;
        height: 16px;
        border-radius: 4px;
        border: 1.5px solid {p["input_border"]};
        background-color: {p["input_bg"]};
    }}
    QCheckBox#upscaleCheckBox::indicator:hover {{
        border-color: {p["accent_blue"]};
    }}
    QCheckBox#upscaleCheckBox::indicator:checked {{
        background-color: {p["accent_blue"]};
        border-color: {p["accent_blue"]};
    }}
    #upscaleCombo {{
        background-color: {p["input_bg"]};
        border: 1px solid {p["input_border"]};
        border-radius: 6px;
        padding: 4px 10px;
        min-height: 18px;
        font-size: 12px;
        color: {p["text_primary"]};
    }}
    #upscaleCombo:focus {{
        border: 1.5px solid {p["input_focus_border"]};
    }}
    #upscaleCombo:disabled {{
        background-color: {p["subcard_bg"]};
        color: {p["text_muted"]};
    }}
    #upscaleCombo::drop-down {{
        border: none;
        width: 20px;
        subcontrol-origin: padding;
        subcontrol-position: top right;
    }}
    #upscaleCombo QAbstractItemView {{
        background-color: {p["card_bg"]};
        border: 1px solid {p["card_border"]};
        selection-background-color: {p["accent_blue"]};
        selection-color: #FFFFFF;
        padding: 4px;
        border-radius: 6px;
    }}
    #upscaleArrowLabel {{
        color: {p["text_muted"]};
        font-weight: 700;
    }}
    #upscaleInfoLabel {{
        padding: 2px;
    }}

    /* Aviso de alto consumo de CPU no Upscaling */
    #upscaleWarningBox {{
        background-color: {p["warning_box_bg"]};
        border: 1px solid {p["warning_box_border"]};
        border-radius: 8px;
        margin-top: 4px;
    }}
    #upscaleWarningTitle {{
        font-size: 11px;
        font-weight: 700;
        color: {p["warning_title"]};
    }}
    #upscaleWarningBody {{
        font-size: 11px;
        color: {p["warning_text"]};
    }}

    /* Badges e tags */
    #versionBadge {{
        background-color: {p["accent_soft_bg"]};
        border: 1px solid {p["accent_soft_border"]};
        border-radius: 12px;
        padding: 4px 12px;
        font-size: 12px;
        font-weight: 700;
        color: {p["accent_blue"]};
    }}
    """
