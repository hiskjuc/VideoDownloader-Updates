"""
Camada de integração (Bridge / ViewModel) entre Python e Qt Quick (QML) para o VANO.
Conecta a interface QML ao backend real (downloader.py, updater.py, version.py e i18n.py)
via QObject, Signal, Slot e Property, preservando total desacoplamento e concorrência segura.
"""

from __future__ import annotations

import os
import pathlib
import sys
import tempfile
from collections import deque

from PySide6.QtCore import (
    Property,
    QCoreApplication,
    QObject,
    QSettings,
    QThread,
    QUrl,
    Signal,
    Slot,
)
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QFileDialog

from downloader import (
    AUDIO_BITRATES,
    AUDIO_FORMATS,
    VIDEO_FORMATS,
    VIDEO_RESOLUTIONS,
    download_video,
    extract_media_info,
    get_fallback_browser,
)
from i18n import (
    install_translator,
    resolve_language,
    translate_bitrate_label,
    translate_core_message,
    translate_resolution_label,
)
from updater import UpdateChecker, UpdateDownloader, format_release_notes
from version import GITHUB_OWNER, GITHUB_REPO, __version__


def _get_base_dir() -> pathlib.Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return pathlib.Path(sys._MEIPASS)
    return pathlib.Path(__file__).resolve().parent.parent


BASE_DIR = _get_base_dir()

VIDEO_FORMAT_OPTIONS = [
    {"id": "mp4", "label": "MP4 (Vídeo)"},
    {"id": "mkv", "label": "MKV (Matroska)"},
    {"id": "webm", "label": "WebM"},
    {"id": "mov", "label": "MOV"},
    {"id": "avi", "label": "AVI"},
]

AUDIO_FORMAT_OPTIONS = [
    {"id": "mp3", "label": "MP3 (Áudio)"},
    {"id": "m4a", "label": "M4A (AAC)"},
    {"id": "opus", "label": "Opus"},
    {"id": "wav", "label": "WAV (Lossless)"},
    {"id": "flac", "label": "FLAC (Lossless)"},
]

UPSCALE_TARGETS = [
    (1080, "1080p", "1080p (Full HD)"),
    (1440, "1440p", "1440p (2K)"),
    (2160, "2160p", "2160p (4K)"),
]

STRINGS = {
    "pt_BR": {
        "subtitle": "Baixe vídeos e áudios com precisão e simplicidade",
        "nav_home": "Início",
        "nav_settings": "Configurações",
        "nav_info": "Informações",
        "url_label": "URL da mídia",
        "url_hint": "Cole um link público para inspecionar formatos e qualidades reais",
        "url_placeholder": "Cole aqui o link do vídeo ou áudio...",
        "inspect_btn": "Analisar",
        "inspecting_btn": "Analisando...",
        "empty_title": "Pronto para extrair sua mídia",
        "empty_desc": "Cole uma URL acima para carregar metadados reais, escolher vídeo ou áudio, definir qualidade e salvar localmente sem sobrescrever arquivos.",
        "mode_video": "Vídeo",
        "mode_audio": "Somente Áudio",
        "format_label": "Formato",
        "quality_video_label": "Resolução",
        "quality_audio_label": "Taxa de bits",
        "dest_label": "Pasta de destino",
        "choose_folder": "Escolher pasta",
        "upscale_label": "Melhorar resolução (Upscaling FFmpeg Lanczos)",
        "upscale_warn_title": "Atenção: processamento intenso",
        "upscale_warn_body": "O upscaling convencional via Lanczos consome bastante CPU e pode levar mais tempo em vídeos longos, sem recuperar detalhes inexistentes na gravação original.",
        "download_btn": "Baixar",
        "preparing_btn": "Preparando...",
        "downloading_btn": "Baixando...",
        "cancel_btn": "Cancelar",
        "cancelling_btn": "Cancelando...",
        "status_idle": "Pronto para baixar",
        "status_analyzing": "Analisando formatos disponíveis...",
        "status_analyzed": "Mídia pronta para download",
        "status_preparing": "Preparando download...",
        "status_downloading": "Baixando mídia...",
        "status_completed": "Download concluído com sucesso",
        "status_cancelled": "Download cancelado pelo usuário",
        "invalid_url": "Informe uma URL válida iniciando com http:// ou https://.",
        "max_res": "Máx.",
        "theme_light": "Claro",
        "theme_dark": "Escuro",
        "open_folder_hint": "Salvando em",
        "new_download": "Baixar novamente",
        # Settings
        "settings_title": "Configurações",
        "settings_subtitle": "Personalize aparência, idioma, cookies e atualizações do VANO.",
        "sec_appearance": "Aparência",
        "sec_appearance_desc": "Escolha entre os modos Claro e Escuro com aplicação imediata.",
        "sec_language": "Idioma",
        "sec_language_desc": "Siga o idioma do sistema ou selecione Português (Brasil) / Inglês.",
        "lang_system": "Automático (Sistema)",
        "lang_pt_br": "Português (Brasil)",
        "lang_en": "English",
        "sec_cookies": "Cookies e autenticação",
        "sec_cookies_desc": "Navegador usado para mídias restritas, com fallback automático para vídeos públicos.",
        "browser_auto": "Automático (Navegador detectado)",
        "sec_updates": "Atualizações do sistema",
        "sec_updates_desc": "Verifique novas releases oficiais no GitHub com validação SHA-256.",
        "check_updates_btn": "Verificar atualizações",
        "checking_updates": "Verificando...",
        "update_up_to_date": "Você já está usando a versão mais recente (v{ver}).",
        "update_available_title": "Nova versão disponível",
        "update_available_msg": "Versão atual: v{local}  →  Nova versão: v{remote}",
        "update_download_btn": "Baixar atualização",
        "update_later_btn": "Depois",
        # Info & Licenses
        "info_title": "Sobre o VANO",
        "info_desc": "Aplicativo desktop moderno para extração e download local de vídeos e áudios.",
        "info_version": "Versão {ver}",
        "info_credits_title": "Ferramentas Integradas",
        "info_ytdlp_desc": "Motor open-source para extração de metadados e download de mídias.",
        "info_ffmpeg_desc": "Processamento, conversão, mesclagem e upscaling Lanczos embutidos.",
        "info_project_title": "Projeto & Código-Fonte",
        "info_project_desc": "Repositório oficial no GitHub, histórico de versões e atualizações.",
        "info_repo_btn": "Repositório no GitHub",
        "info_license_title": "Licenciamento & Avisos de Terceiros",
        "info_license_desc": "O código-fonte próprio do VANO é licenciado sob GNU GPL-3.0-only. Consulte a licença e os avisos das dependências empacotadas.",
        "info_licenses_btn": "Visualizar licenças e avisos",
        "licenses_dialog_title": "Licenças e Avisos de Terceiros",
        "open_licenses_folder": "Abrir pasta LICENSES",
        "close_btn": "Fechar",
    },
    "en": {
        "subtitle": "Download videos and audio with precision and simplicity",
        "nav_home": "Home",
        "nav_settings": "Settings",
        "nav_info": "About",
        "url_label": "Media URL",
        "url_hint": "Paste a public link to inspect real formats and qualities",
        "url_placeholder": "Paste the video or audio link here...",
        "inspect_btn": "Inspect",
        "inspecting_btn": "Inspecting...",
        "empty_title": "Ready to extract your media",
        "empty_desc": "Paste a URL above to load real metadata, choose video or audio, pick quality, and save locally without overwriting existing files.",
        "mode_video": "Video",
        "mode_audio": "Audio Only",
        "format_label": "Format",
        "quality_video_label": "Resolution",
        "quality_audio_label": "Bitrate",
        "dest_label": "Destination folder",
        "choose_folder": "Choose folder",
        "upscale_label": "Enhance resolution (FFmpeg Lanczos Upscaling)",
        "upscale_warn_title": "Warning: intensive processing",
        "upscale_warn_body": "Conventional Lanczos upscaling uses significant CPU and may take longer on long videos without recovering details absent from the source.",
        "download_btn": "Download",
        "preparing_btn": "Preparing...",
        "downloading_btn": "Downloading...",
        "cancel_btn": "Cancel",
        "cancelling_btn": "Cancelling...",
        "status_idle": "Ready to download",
        "status_analyzing": "Inspecting available formats...",
        "status_analyzed": "Media ready to download",
        "status_preparing": "Preparing download...",
        "status_downloading": "Downloading media...",
        "status_completed": "Download completed successfully",
        "status_cancelled": "Download cancelled by user",
        "invalid_url": "Enter a valid URL starting with http:// or https://.",
        "max_res": "Max",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "open_folder_hint": "Saving to",
        "new_download": "Download again",
        # Settings
        "settings_title": "Settings",
        "settings_subtitle": "Customize appearance, language, cookies, and VANO updates.",
        "sec_appearance": "Appearance",
        "sec_appearance_desc": "Switch instantly between Light and Dark modes.",
        "sec_language": "Language",
        "sec_language_desc": "Follow the system language or select Português (Brasil) / English.",
        "lang_system": "Automatic (System)",
        "lang_pt_br": "Português (Brasil)",
        "lang_en": "English",
        "sec_cookies": "Cookies & authentication",
        "sec_cookies_desc": "Browser used for restricted media, with automatic fallback for public videos.",
        "browser_auto": "Automatic (Detected browser)",
        "sec_updates": "System updates",
        "sec_updates_desc": "Check official GitHub releases with SHA-256 verification.",
        "check_updates_btn": "Check for updates",
        "checking_updates": "Checking...",
        "update_up_to_date": "You are already running the latest version (v{ver}).",
        "update_available_title": "New version available",
        "update_available_msg": "Current version: v{local}  →  New version: v{remote}",
        "update_download_btn": "Download update",
        "update_later_btn": "Later",
        # Info & Licenses
        "info_title": "About VANO",
        "info_desc": "Modern desktop application for local video and audio extraction.",
        "info_version": "Version {ver}",
        "info_credits_title": "Integrated Tools",
        "info_ytdlp_desc": "Open-source engine for metadata extraction and media downloads.",
        "info_ffmpeg_desc": "Bundled media processing, conversion, muxing, and Lanczos upscaling.",
        "info_project_title": "Project & Source Code",
        "info_project_desc": "Official GitHub repository, release history, and updates.",
        "info_repo_btn": "GitHub Repository",
        "info_license_title": "Licensing & Third-Party Notices",
        "info_license_desc": "VANO's own source code is licensed under GNU GPL-3.0-only. Review the license and bundled dependency notices.",
        "info_licenses_btn": "View licenses and notices",
        "licenses_dialog_title": "Licenses & Third-Party Notices",
        "open_licenses_folder": "Open LICENSES folder",
        "close_btn": "Close",
    },
}


class _QmlMediaInfoWorker(QThread):
    info_ready = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, url: str, active_browser: str | None = None) -> None:
        super().__init__()
        self.url = url
        self.active_browser = active_browser
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        try:
            if self._cancelled:
                return
            res = extract_media_info(self.url, active_browser=self.active_browser)
            if self._cancelled:
                return
            if res.get("sucesso"):
                self.info_ready.emit(res)
            else:
                self.error_occurred.emit(
                    str(res.get("mensagem") or "Erro ao obter dados da mídia")
                )
        except Exception as exc:
            if not self._cancelled:
                self.error_occurred.emit(str(exc))


class _QmlDownloadWorker(QThread):
    progress_updated = Signal(dict)
    finished_download = Signal(str, str)

    def __init__(
        self,
        url: str,
        dest_folder: str,
        output_format: str,
        video_quality: str,
        audio_quality: str,
        upscale_quality: str | None = None,
        active_browser: str | None = None,
    ) -> None:
        super().__init__()
        self.url = url
        self.dest_folder = dest_folder
        self.output_format = output_format
        self.video_quality = video_quality
        self.audio_quality = audio_quality
        self.upscale_quality = upscale_quality
        self.active_browser = active_browser
        self._cancelled = False
        self._speed_hist: deque[float] = deque(maxlen=15)

    def cancel(self) -> None:
        self._cancelled = True

    def _is_cancelled(self) -> bool:
        return self._cancelled

    def _on_progress(self, raw: dict) -> None:
        if self._cancelled:
            return
        status = raw.get("status")
        if status == "downloading":
            downloaded = raw.get("downloaded_bytes") or 0
            total = raw.get("total_bytes") or raw.get("total_bytes_estimate") or 0
            speed = raw.get("speed")
            eta = raw.get("eta")

            pct = 0.0
            if total and total > 0:
                pct = max(0.0, min(100.0, (downloaded / total) * 100.0))

            avg_speed = 0.0
            if speed and speed > 0:
                self._speed_hist.append(float(speed))
                avg_speed = sum(self._speed_hist) / len(self._speed_hist)

            self.progress_updated.emit(
                {
                    "status": "downloading",
                    "percent": round(pct, 1),
                    "downloaded_bytes": int(downloaded),
                    "total_bytes": int(total),
                    "speed_bps": avg_speed,
                    "eta_seconds": int(eta) if eta is not None and eta >= 0 else -1,
                }
            )
        elif status == "processing":
            self.progress_updated.emit(
                {
                    "status": "processing",
                    "action": str(raw.get("action") or "Processando mídia..."),
                }
            )

    def run(self) -> None:
        try:
            status, message = download_video(
                self.url,
                self.dest_folder,
                output_format=self.output_format,
                video_quality=self.video_quality,
                audio_quality=self.audio_quality,
                upscale_quality=self.upscale_quality,
                progress_callback=self._on_progress,
                is_cancelled=self._is_cancelled,
                active_browser=self.active_browser,
            )
            self.finished_download.emit(status, message or "")
        except Exception as exc:
            self.finished_download.emit("erro", str(exc))


class VanoQmlBridge(QObject):
    """ViewModel unificado exposto ao QML como `vanoBridge`."""

    themeChanged = Signal()
    languageChanged = Signal()
    urlChanged = Signal()
    modeChanged = Signal()
    formatChanged = Signal()
    qualityChanged = Signal()
    upscaleChanged = Signal()
    destFolderChanged = Signal()
    browserChanged = Signal()
    mediaInfoChanged = Signal()
    downloadStateChanged = Signal()
    progressChanged = Signal()
    errorChanged = Signal()
    updateChanged = Signal()
    toastRequested = Signal(str, str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._settings = QSettings("VideoDownloaderApp", "VideoDownloader")
        self._is_dark = str(self._settings.value("theme", "dark")) == "dark"
        self._language_pref = str(self._settings.value("language", "system"))
        self._language = resolve_language(self._language_pref)
        self._lang_rev = 0

        self._preferred_browser = str(self._settings.value("preferred_browser", "auto"))

        self._url = ""
        formato_salvo = str(self._settings.value("output_format", "mp4")).lower()
        modo_salvo = str(self._settings.value("download_mode", "")).lower()
        if modo_salvo in ("video", "audio"):
            self._mode = modo_salvo
        else:
            self._mode = "audio" if formato_salvo in AUDIO_FORMATS else "video"
        valid_fmts = VIDEO_FORMATS if self._mode == "video" else AUDIO_FORMATS
        self._selected_format = formato_salvo if formato_salvo in valid_fmts else ("mp4" if self._mode == "video" else "mp3")
        self._selected_quality = "best"
        self._dest_folder = str(
            self._settings.value("dest_folder", str(pathlib.Path.home() / "Downloads"))
        )

        self._has_media = False
        self._media_title = ""
        self._media_platform = ""
        self._media_duration = ""
        self._media_max_res = ""
        self._media_max_height = 0
        self._media_thumbnail = ""
        self._last_raw_resolutions = None
        self._available_video_qualities: list[dict] = self._build_video_qualities(None)

        self._upscale_enabled = False
        self._upscale_options: list[dict] = []
        self._upscale_target = ""

        self._download_state = "idle"
        self._status_text = self._str("status_idle")
        self._error_message = ""
        self._progress_percent = 0.0
        self._speed_text = ""
        self._downloaded_text = ""
        self._eta_text = ""

        self._update_checking = False
        self._update_available = False
        self._update_downloading = False
        self._update_download_percent = 0.0
        self._update_remote_version = ""
        self._update_notes = ""
        self._update_status_text = ""
        self._pending_update_payload: tuple | None = None

        self._info_worker: _QmlMediaInfoWorker | None = None
        self._download_worker: _QmlDownloadWorker | None = None
        self._update_checker: UpdateChecker | None = None
        self._update_downloader: UpdateDownloader | None = None

        self._license_docs = self._discover_license_docs()

    def _str(self, key: str) -> str:
        table = STRINGS.get(self._language, STRINGS["pt_BR"])
        return table.get(key, key)

    @Slot(str, result=str)
    def t(self, key: str) -> str:
        return self._str(key)

    # --- App Metadata & Brand Assets ---
    @Property(str, constant=True)
    def appVersion(self) -> str:
        return __version__

    @Property(str, constant=True)
    def githubUrl(self) -> str:
        return f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}"

    @Property(str, constant=True)
    def brandSymbolUrl(self) -> str:
        p = BASE_DIR / "assets" / "brand" / "svg" / "vano-symbol.svg"
        return QUrl.fromLocalFile(str(p)).toString() if p.is_file() else ""

    @Property(str, constant=True)
    def logoHorizontalLightUrl(self) -> str:
        p = BASE_DIR / "assets" / "brand" / "png" / "vano-logo-horizontal-hires.png"
        return QUrl.fromLocalFile(str(p)).toString() if p.is_file() else ""

    @Property(str, constant=True)
    def logoHorizontalDarkUrl(self) -> str:
        p = BASE_DIR / "assets" / "brand" / "png" / "vano-logo-dark-hires.png"
        return QUrl.fromLocalFile(str(p)).toString() if p.is_file() else ""

    # --- Theme ---
    @Property(bool, notify=themeChanged)
    def isDark(self) -> bool:
        return self._is_dark

    @Slot(bool)
    def setDark(self, value: bool) -> None:
        if self._is_dark != value:
            self._is_dark = value
            self._settings.setValue("theme", "dark" if value else "light")
            self.themeChanged.emit()

    @Slot()
    def toggleTheme(self) -> None:
        self.setDark(not self._is_dark)

    # --- Language ---
    @Property(str, notify=languageChanged)
    def language(self) -> str:
        return self._language

    @Property(str, notify=languageChanged)
    def languagePref(self) -> str:
        return self._language_pref

    @Property(int, notify=languageChanged)
    def langRev(self) -> int:
        return self._lang_rev

    @Property("QVariantList", notify=languageChanged)
    def languageOptions(self) -> list[dict]:
        return [
            {"id": "system", "label": self._str("lang_system")},
            {"id": "pt_BR", "label": self._str("lang_pt_br")},
            {"id": "en", "label": self._str("lang_en")},
        ]

    @Slot(str)
    def setLanguage(self, lang_pref: str) -> None:
        pref = lang_pref if lang_pref in ("system", "pt_BR", "en") else "system"
        resolved = resolve_language(pref)
        if pref == self._language_pref and resolved == self._language:
            return
        self._language_pref = pref
        self._language = resolved
        self._lang_rev += 1
        app = QCoreApplication.instance()
        if app is not None:
            install_translator(app, resolved)
        self._settings.setValue("language", pref)
        self._available_video_qualities = self._build_video_qualities(self._last_raw_resolutions)
        if self._download_state == "idle":
            self._status_text = self._str("status_idle")
        elif self._download_state == "analyzed":
            self._status_text = self._str("status_analyzed")
        self.languageChanged.emit()
        self.browserChanged.emit()
        self.qualityChanged.emit()
        self.downloadStateChanged.emit()

    # --- Browser Cookies ---
    @Property(str, notify=browserChanged)
    def preferredBrowser(self) -> str:
        return self._preferred_browser

    @Property("QVariantList", notify=browserChanged)
    def browserOptions(self) -> list[dict]:
        return [
            {"id": "auto", "label": self._str("browser_auto")},
            {"id": "chrome", "label": "Google Chrome"},
            {"id": "edge", "label": "Microsoft Edge"},
            {"id": "firefox", "label": "Mozilla Firefox"},
            {"id": "brave", "label": "Brave"},
        ]

    @Slot(str)
    def setPreferredBrowser(self, browser: str) -> None:
        if browser and browser != self._preferred_browser:
            self._preferred_browser = browser
            self._settings.setValue("preferred_browser", browser)
            self.browserChanged.emit()

    def _active_browser(self) -> str | None:
        if self._preferred_browser == "auto":
            return get_fallback_browser()
        return self._preferred_browser

    # --- URL ---
    @Property(str, notify=urlChanged)
    def url(self) -> str:
        return self._url

    @Slot(str)
    def setUrl(self, value: str) -> None:
        if self._url != value:
            self._url = value
            self.urlChanged.emit()
            if not value.strip() and self._download_state not in ("preparing", "downloading"):
                self._reset_media()

    # --- Mode / Format / Quality / Upscaling / Dest ---
    @Property(str, notify=modeChanged)
    def mode(self) -> str:
        return self._mode

    @Slot(str)
    def setMode(self, new_mode: str) -> None:
        if new_mode not in ("video", "audio") or new_mode == self._mode:
            return
        self._mode = new_mode
        self._selected_format = "mp4" if new_mode == "video" else "mp3"
        self._selected_quality = "best"
        self._settings.setValue("download_mode", self._mode)
        self._settings.setValue("output_format", self._selected_format)
        if new_mode == "audio" and self._upscale_enabled:
            self._upscale_enabled = False
            self.upscaleChanged.emit()
        self.modeChanged.emit()
        self.formatChanged.emit()
        self.qualityChanged.emit()

    @Property("QVariantList", notify=modeChanged)
    def formatOptions(self) -> list[dict]:
        return VIDEO_FORMAT_OPTIONS if self._mode == "video" else AUDIO_FORMAT_OPTIONS

    @Property(str, notify=formatChanged)
    def selectedFormat(self) -> str:
        return self._selected_format

    @Slot(str)
    def setSelectedFormat(self, fmt: str) -> None:
        clean = (fmt or "").lower().strip()
        valid = VIDEO_FORMATS if self._mode == "video" else AUDIO_FORMATS
        if clean in valid and clean != self._selected_format:
            self._selected_format = clean
            self._settings.setValue("output_format", clean)
            self.formatChanged.emit()

    @Property("QVariantList", notify=qualityChanged)
    def qualityOptions(self) -> list[dict]:
        if self._mode == "audio":
            return [
                {"id": k, "label": translate_bitrate_label(k, lbl)}
                for k, lbl in AUDIO_BITRATES
            ]
        return self._available_video_qualities

    @Property(str, notify=qualityChanged)
    def selectedQuality(self) -> str:
        return self._selected_quality

    @Slot(str)
    def setSelectedQuality(self, qual: str) -> None:
        if qual and qual != self._selected_quality:
            self._selected_quality = qual
            self.qualityChanged.emit()

    @Property(bool, notify=upscaleChanged)
    def upscaleAvailable(self) -> bool:
        return self._mode == "video" and len(self._upscale_options) > 0

    @Property(bool, notify=upscaleChanged)
    def upscaleEnabled(self) -> bool:
        return self._upscale_enabled

    @Slot(bool)
    def setUpscaleEnabled(self, enabled: bool) -> None:
        if self._upscale_enabled != enabled:
            self._upscale_enabled = enabled
            self.upscaleChanged.emit()

    @Property("QVariantList", notify=upscaleChanged)
    def upscaleOptions(self) -> list[dict]:
        return self._upscale_options

    @Property(str, notify=upscaleChanged)
    def upscaleTarget(self) -> str:
        return self._upscale_target

    @Slot(str)
    def setUpscaleTarget(self, target: str) -> None:
        if target and target != self._upscale_target:
            self._upscale_target = target
            self.upscaleChanged.emit()

    @Property(str, notify=destFolderChanged)
    def destFolder(self) -> str:
        return self._dest_folder

    @Slot(str)
    def setDestFolder(self, path: str) -> None:
        if path and path != self._dest_folder:
            self._dest_folder = path
            self._settings.setValue("dest_folder", path)
            self.destFolderChanged.emit()

    @Slot()
    def chooseFolder(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            None, self._str("choose_folder"), self._dest_folder
        )
        if chosen:
            self.setDestFolder(chosen)

    # --- Media Preview ---
    @Property(bool, notify=mediaInfoChanged)
    def hasMedia(self) -> bool:
        return self._has_media

    @Property(str, notify=mediaInfoChanged)
    def mediaTitle(self) -> str:
        return self._media_title

    @Property(str, notify=mediaInfoChanged)
    def mediaPlatform(self) -> str:
        return self._media_platform

    @Property(str, notify=mediaInfoChanged)
    def mediaDuration(self) -> str:
        return self._media_duration

    @Property(str, notify=mediaInfoChanged)
    def mediaMaxRes(self) -> str:
        return self._media_max_res

    @Property(str, notify=mediaInfoChanged)
    def mediaThumbnail(self) -> str:
        return self._media_thumbnail

    # --- State & Progress ---
    @Property(str, notify=downloadStateChanged)
    def downloadState(self) -> str:
        return self._download_state

    @Property(str, notify=downloadStateChanged)
    def statusText(self) -> str:
        return self._status_text

    @Property(str, notify=errorChanged)
    def errorMessage(self) -> str:
        return self._error_message

    @Property(float, notify=progressChanged)
    def progressPercent(self) -> float:
        return self._progress_percent

    @Property(str, notify=progressChanged)
    def speedText(self) -> str:
        return self._speed_text

    @Property(str, notify=progressChanged)
    def downloadedText(self) -> str:
        return self._downloaded_text

    @Property(str, notify=progressChanged)
    def etaText(self) -> str:
        return self._eta_text

    # --- Licenses ---
    def _discover_license_docs(self) -> list[dict]:
        docs: list[dict] = []
        candidates = [
            ("Avisos de Terceiros (THIRD_PARTY_NOTICES.md)", BASE_DIR / "THIRD_PARTY_NOTICES.md"),
            ("Licença VANO (GNU GPL-3.0-only)", BASE_DIR / "LICENSE"),
            ("Licença FFmpeg (LICENSE-FFMPEG.txt)", BASE_DIR / "LICENSE-FFMPEG.txt"),
        ]
        for title, path in candidates:
            if path.is_file():
                docs.append({"title": title, "path": str(path)})

        lic_dir = BASE_DIR / "LICENSES"
        if lic_dir.is_dir():
            for f in sorted(lic_dir.iterdir()):
                if f.is_file():
                    docs.append({"title": f"LICENSES/{f.name}", "path": str(f)})
        return docs

    @Property("QVariantList", constant=True)
    def licenseDocs(self) -> list[dict]:
        return [{"id": str(i), "label": d["title"]} for i, d in enumerate(self._license_docs)]

    @Slot(int, result=str)
    def readLicenseDoc(self, index: int) -> str:
        if 0 <= index < len(self._license_docs):
            try:
                return pathlib.Path(self._license_docs[index]["path"]).read_text(
                    encoding="utf-8", errors="replace"
                )
            except OSError as exc:
                return str(exc)
        return ""

    @Slot()
    def openLicensesFolder(self) -> None:
        lic_dir = BASE_DIR / "LICENSES"
        if lic_dir.is_dir():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(lic_dir)))

    @Slot()
    def openGithubRepo(self) -> None:
        QDesktopServices.openUrl(QUrl(self.githubUrl))

    # --- Updater ---
    @Property(bool, notify=updateChanged)
    def updateChecking(self) -> bool:
        return self._update_checking

    @Property(bool, notify=updateChanged)
    def updateAvailable(self) -> bool:
        return self._update_available

    @Property(bool, notify=updateChanged)
    def updateDownloading(self) -> bool:
        return self._update_downloading

    @Property(float, notify=updateChanged)
    def updateDownloadPercent(self) -> float:
        return self._update_download_percent

    @Slot()
    def startUpdateDownload(self) -> None:
        if not self._pending_update_payload or self._update_downloading:
            return
        installer_url, checksum_url, api_sha256 = self._pending_update_payload
        self._update_downloading = True
        self._update_download_percent = 0.0
        self.updateChanged.emit()
        self._update_downloader = UpdateDownloader(
            installer_url,
            checksum_url,
            tempfile.gettempdir(),
            expected_digest=api_sha256,
            parent=self,
        )
        self._update_downloader.progress.connect(self._on_update_dl_progress)
        self._update_downloader.finished_download.connect(self._on_update_dl_finished)
        self._update_downloader.error.connect(self._on_update_dl_error)
        self._update_downloader.start()

    @Slot()
    def cancelUpdateDownload(self) -> None:
        if self._update_downloader and self._update_downloader.isRunning():
            self._update_downloader.cancel()
        self._update_downloading = False
        self.updateChanged.emit()

    def _on_update_dl_progress(self, val: int) -> None:
        self._update_download_percent = float(val)
        self.updateChanged.emit()

    def _on_update_dl_finished(self, installer_path: str) -> None:
        self._update_downloading = False
        self._update_download_percent = 100.0
        self.updateChanged.emit()
        self.toastRequested.emit(f"Installer verified: {os.path.basename(installer_path)}", "success")

    def _on_update_dl_error(self, err: str) -> None:
        self._update_downloading = False
        self._update_status_text = translate_core_message(err)
        self.updateChanged.emit()
        self.toastRequested.emit(self._update_status_text, "danger")

    @Property(str, notify=updateChanged)
    def updateRemoteVersion(self) -> str:
        return self._update_remote_version

    @Property(str, notify=updateChanged)
    def updateNotes(self) -> str:
        return self._update_notes

    @Property(str, notify=updateChanged)
    def updateStatusText(self) -> str:
        return self._update_status_text

    @Slot()
    def checkUpdates(self) -> None:
        if self._update_checker and self._update_checker.isRunning():
            return
        self._update_checking = True
        self._update_status_text = self._str("checking_updates")
        self.updateChanged.emit()

        self._update_checker = UpdateChecker(__version__, GITHUB_OWNER, GITHUB_REPO, parent=self)
        self._update_checker.update_available.connect(self._on_update_available)
        self._update_checker.no_update.connect(self._on_no_update)
        self._update_checker.error.connect(self._on_update_error)
        self._update_checker.start()

    def _on_update_available(self, remote_ver, installer_url, checksum_url, notes, api_sha256) -> None:
        self._update_checking = False
        self._update_available = True
        self._update_remote_version = str(remote_ver).lstrip("vV")
        self._update_notes = format_release_notes(notes or "")
        self._pending_update_payload = (installer_url, checksum_url, api_sha256)
        self._update_status_text = self._str("update_available_msg").format(
            local=__version__, remote=self._update_remote_version
        )
        self.updateChanged.emit()

    def _on_no_update(self) -> None:
        self._update_checking = False
        self._update_available = False
        self._update_status_text = self._str("update_up_to_date").format(ver=__version__)
        self.updateChanged.emit()
        self.toastRequested.emit(self._update_status_text, "success")

    def _on_update_error(self, err_msg: str) -> None:
        self._update_checking = False
        self._update_status_text = translate_core_message(err_msg)
        self.updateChanged.emit()
        self.toastRequested.emit(self._update_status_text, "warning")

    # --- Actions ---
    @Slot()
    def analyzeUrl(self) -> None:
        clean = self._url.strip()
        if not (clean.startswith("http://") or clean.startswith("https://")):
            self._set_error(self._str("invalid_url"))
            return

        if self._info_worker and self._info_worker.isRunning():
            self._info_worker.cancel()

        self._error_message = ""
        self.errorChanged.emit()
        self._set_state("analyzing", self._str("status_analyzing"))

        self._info_worker = _QmlMediaInfoWorker(clean, active_browser=self._active_browser())
        self._info_worker.info_ready.connect(self._on_info_ready)
        self._info_worker.error_occurred.connect(self._on_info_error)
        self._info_worker.start()

    @Slot()
    def startDownload(self) -> None:
        clean = self._url.strip()
        if not (clean.startswith("http://") or clean.startswith("https://")):
            self._set_error(self._str("invalid_url"))
            return
        if self._download_worker and self._download_worker.isRunning():
            return

        self._error_message = ""
        self.errorChanged.emit()
        self._progress_percent = 0.0
        self._speed_text = ""
        self._downloaded_text = ""
        self._eta_text = ""
        self.progressChanged.emit()
        self._set_state("preparing", self._str("status_preparing"))

        v_qual = self._selected_quality if self._mode == "video" else "best"
        a_qual = self._selected_quality if self._mode == "audio" else "best"
        up_qual = (
            self._upscale_target
            if (self._mode == "video" and self._upscale_enabled and self._upscale_target)
            else None
        )

        self._download_worker = _QmlDownloadWorker(
            clean,
            self._dest_folder,
            self._selected_format,
            v_qual,
            a_qual,
            upscale_quality=up_qual,
            active_browser=self._active_browser(),
        )
        self._download_worker.progress_updated.connect(self._on_download_progress)
        self._download_worker.finished_download.connect(self._on_download_finished)
        self._download_worker.start()

    @Slot()
    def cancelDownload(self) -> None:
        if self._download_worker and self._download_worker.isRunning():
            self._download_worker.cancel()
            self._status_text = self._str("cancelling_btn")
            self.downloadStateChanged.emit()

    @Slot()
    def shutdown(self) -> None:
        if self._info_worker and self._info_worker.isRunning():
            self._info_worker.cancel()
            self._info_worker.wait(1500)
        if self._download_worker and self._download_worker.isRunning():
            self._download_worker.cancel()
            self._download_worker.wait(2500)
        if self._update_checker and self._update_checker.isRunning():
            self._update_checker.wait(1000)

    # --- Internal helpers ---
    def _reset_media(self) -> None:
        self._has_media = False
        self._media_title = ""
        self._media_platform = ""
        self._media_duration = ""
        self._media_max_res = ""
        self._media_max_height = 0
        self._media_thumbnail = ""
        self._last_raw_resolutions = None
        self._available_video_qualities = self._build_video_qualities(None)
        self._upscale_enabled = False
        self._upscale_options = []
        self._upscale_target = ""
        self._error_message = ""
        self.mediaInfoChanged.emit()
        self.qualityChanged.emit()
        self.upscaleChanged.emit()
        self.errorChanged.emit()
        self._set_state("idle", self._str("status_idle"))

    def _set_state(self, state: str, status_text: str) -> None:
        self._download_state = state
        self._status_text = status_text
        self.downloadStateChanged.emit()

    def _set_error(self, msg: str) -> None:
        self._error_message = msg
        self.errorChanged.emit()
        self._set_state("error", msg)
        self.toastRequested.emit(msg, "danger")

    def _build_video_qualities(self, raw_resolutions: list | None) -> list[dict]:
        opts = [{"id": "best", "label": translate_resolution_label("best", "Melhor disponível (padrão)")}]
        if raw_resolutions:
            for k, lbl in raw_resolutions:
                if k != "best":
                    opts.append({"id": k, "label": lbl})
        else:
            for k, lbl in VIDEO_RESOLUTIONS:
                if k != "best":
                    opts.append({"id": k, "label": lbl})
        return opts

    @staticmethod
    def _format_duration(seconds) -> str:
        if not seconds:
            return ""
        try:
            total = int(seconds)
            if total <= 0:
                return ""
            m, s = divmod(total, 60)
            h, m = divmod(m, 60)
            return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"
        except (TypeError, ValueError):
            return ""

    @staticmethod
    def _format_bytes(num_bytes: int) -> str:
        if num_bytes <= 0:
            return ""
        mb = num_bytes / (1024 * 1024)
        return f"{mb / 1024:.2f} GB" if mb >= 1024 else f"{mb:.1f} MB"

    @staticmethod
    def _format_speed(bps: float) -> str:
        if bps <= 0:
            return ""
        mb_s = bps / (1024 * 1024)
        return f"{mb_s:.1f} MB/s" if mb_s >= 1.0 else f"{bps / 1024:.0f} KB/s"

    def _on_info_ready(self, info: dict) -> None:
        self._has_media = True
        self._media_title = str(info.get("title") or "").strip()
        ext = str(info.get("extractor") or "").strip()
        self._media_platform = ext.capitalize() if ext and ext.lower() != "desconhecido" else ""
        self._media_duration = self._format_duration(info.get("duration"))
        max_h = int(info.get("max_height") or 0)
        self._media_max_height = max_h
        self._media_max_res = f"{max_h}p" if max_h > 0 else ""
        self._media_thumbnail = str(info.get("thumbnail") or "").strip()

        self._last_raw_resolutions = info.get("available_resolutions")
        self._available_video_qualities = self._build_video_qualities(self._last_raw_resolutions)
        self._selected_quality = "best"

        self._upscale_options = [
            {"id": key, "label": lbl}
            for h, key, lbl in UPSCALE_TARGETS
            if max_h > 0 and h > max_h
        ]
        self._upscale_enabled = False
        self._upscale_target = self._upscale_options[0]["id"] if self._upscale_options else ""

        self.mediaInfoChanged.emit()
        self.qualityChanged.emit()
        self.upscaleChanged.emit()
        self._set_state("analyzed", self._str("status_analyzed"))

    def _on_info_error(self, err: str) -> None:
        self._set_error(translate_core_message(err))

    def _on_download_progress(self, data: dict) -> None:
        st = data.get("status")
        if st == "downloading":
            self._progress_percent = float(data.get("percent", 0.0))
            dl_b = int(data.get("downloaded_bytes", 0))
            tot_b = int(data.get("total_bytes", 0))
            if dl_b > 0 and tot_b > 0:
                self._downloaded_text = f"{self._format_bytes(dl_b)} / {self._format_bytes(tot_b)}"
            elif dl_b > 0:
                self._downloaded_text = self._format_bytes(dl_b)
            else:
                self._downloaded_text = ""

            self._speed_text = self._format_speed(float(data.get("speed_bps", 0.0)))
            eta_s = int(data.get("eta_seconds", -1))
            self._eta_text = f"ETA {self._format_duration(eta_s)}" if eta_s > 0 else ""

            self.progressChanged.emit()
            if self._download_state != "downloading":
                self._set_state("downloading", self._str("status_downloading"))
        elif st == "processing":
            action = translate_core_message(str(data.get("action") or ""))
            self._set_state("downloading", action or self._str("status_downloading"))

    def _on_download_finished(self, status: str, message: str) -> None:
        if status == "sucesso":
            self._progress_percent = 100.0
            self._speed_text = ""
            self._eta_text = ""
            self.progressChanged.emit()
            self._set_state("completed", self._str("status_completed"))
            self.toastRequested.emit(self._str("status_completed"), "success")
        elif status == "cancelado":
            self._speed_text = ""
            self._eta_text = ""
            self.progressChanged.emit()
            self._set_state("cancelled", self._str("status_cancelled"))
            self.toastRequested.emit(self._str("status_cancelled"), "warning")
        else:
            self._set_error(translate_core_message(message) if message else "Erro no download.")
