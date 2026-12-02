import pathlib
import time
import os
import ctypes
from ctypes import wintypes
from collections import deque
import tempfile
import traceback

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFileDialog, QProgressBar, QComboBox, QCheckBox,
    QMenuBar, QMessageBox, QProgressDialog, QStackedWidget,
    QFrame, QSizePolicy, QScrollArea
)
from PySide6.QtCore import QThread, Signal, Qt, QSettings, QTimer, QUrl, QCoreApplication
from PySide6.QtGui import (
    QCloseEvent, QStandardItemModel, QStandardItem, QFont, QAction,
    QDesktopServices, QIcon
)

from downloader import (
    download_video, get_fallback_browser, VIDEO_FORMATS, AUDIO_FORMATS,
    VIDEO_RESOLUTIONS, AUDIO_BITRATES, extract_media_info
)
from version import __version__, GITHUB_OWNER, GITHUB_REPO
from updater import UpdateChecker, UpdateDownloader, format_release_notes
from i18n import (
    resolve_language, install_translator,
    translate_resolution_label, translate_bitrate_label, translate_core_message
)

from ui.icons import (
    get_app_icon, get_app_icon_pixmap, get_link_icon, get_folder_icon,
    get_folder_pixmap, get_document_icon, get_document_pixmap,
    get_download_button_icon, get_video_icon, get_audio_icon,
    get_quality_pixmap, get_audio_pixmap, get_warning_pixmap,
    get_info_pixmap, get_sun_icon, get_moon_icon,
    get_refresh_icon, get_external_link_icon
)
from ui.theme import get_theme_palette, get_theme_stylesheet
from ui.widgets import (
    ContentBackgroundWidget, ThemeToggleWidget, SidebarNavButton
)
from ui.pages import build_home_page, build_settings_page, build_info_page
from ui.licenses_dialog import LicensesDialog

EVENT_SYSTEM_FOREGROUND = 0x0003
WINEVENT_OUTOFCONTEXT = 0x0000

WINEVENTPROC = ctypes.WINFUNCTYPE(
    None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND, wintypes.LONG,
    wintypes.LONG, wintypes.DWORD, wintypes.DWORD
)


class MediaInfoWorker(QThread):
    info_ready = Signal(dict)
    error_signal = Signal(str)

    def __init__(self, url, active_browser=None):
        super().__init__()
        self.url = url
        self.active_browser = active_browser
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        try:
            if self._is_cancelled:
                return
            res = extract_media_info(self.url, active_browser=self.active_browser)
            if self._is_cancelled:
                return
            if res.get("sucesso"):
                self.info_ready.emit(res)
            else:
                self.error_signal.emit(res.get("mensagem", "Erro ao obter dados da mídia"))
        except Exception as e:
            if not self._is_cancelled:
                self.error_signal.emit(str(e))


class DownloadWorker(QThread):
    finished_signal = Signal(str, str)
    progress_signal = Signal(dict)

    def __init__(self, url, dest_folder, output_format="mp4", active_browser=None, video_quality="best", audio_quality="best", upscale_quality=None):
        super().__init__()
        self.url = url
        self.dest_folder = dest_folder
        self.output_format = output_format
        self.active_browser = active_browser
        self.video_quality = video_quality
        self.audio_quality = audio_quality
        self.upscale_quality = upscale_quality
        self._is_cancelled = False
        self.speed_history = deque(maxlen=30)
        self.last_text_update = 0

    def cancelar(self):
        self._is_cancelled = True

    def checar_cancelamento(self):
        return self._is_cancelled

    def run(self):
        try:
            status, mensagem = download_video(
                self.url,
                self.dest_folder,
                output_format=self.output_format,
                video_quality=self.video_quality,
                audio_quality=self.audio_quality,
                upscale_quality=self.upscale_quality,
                progress_callback=self.enviar_progresso,
                is_cancelled=self.checar_cancelamento,
                active_browser=self.active_browser
            )
        except Exception as e:
            # Garante que a interface sempre saia do estado de download,
            # registrando o erro em vez de ignorá-lo silenciosamente.
            traceback.print_exc()
            status, mensagem = "erro", f"Falha inesperada no download: {e}"
        self.finished_signal.emit(status, mensagem)

    def format_speed(self, bps):
        if bps >= 1048576:
            return f"{bps/1048576:.1f} MB/s"
        if bps >= 1024:
            return f"{bps/1024:.1f} KB/s"
        return f"{bps:.0f} B/s"

    def format_eta(self, secs):
        secs = int(secs)
        m, s = divmod(secs, 60)
        h, m = divmod(m, 60)
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    def enviar_progresso(self, raw_dados):
        status = raw_dados.get("status")
        if status == "extracting":
            self.progress_signal.emit({"status": "extracting"})
            return

        if status == "downloading":
            percent = raw_dados.get("percent", 0)
            current_speed = raw_dados.get("speed")
            total = raw_dados.get("total_bytes")
            downloaded = raw_dados.get("downloaded_bytes")

            if current_speed is not None:
                self.speed_history.append(current_speed)
            avg_speed = sum(self.speed_history) / len(self.speed_history) if self.speed_history else 0

            now = time.time()
            update_text = False
            text_to_show = ""

            if (now - self.last_text_update) >= 1.0 or percent >= 100:
                self.last_text_update = now
                update_text = True
                if total and downloaded and avg_speed > 0:
                    remaining = total - downloaded
                    eta_secs = remaining / avg_speed
                    eta_str = self.format_eta(eta_secs)
                else:
                    eta_str = "--:--"

                speed_str = self.format_speed(avg_speed)
                percent_str = f"{int(percent)}%"
                text_to_show = f"{percent_str} • {speed_str} • ETA {eta_str}"

            self.progress_signal.emit({
                "status": "downloading",
                "percent": percent,
                "update_text": update_text,
                "text": text_to_show
            })

        elif status == "processing":
            self.progress_signal.emit({
                "status": "processing",
                "action": raw_dados.get("action", "Processando mídia...")
            })


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("VideoDownloaderApp", "VideoDownloader")
        self.current_language_pref = str(self.settings.value("language", "system"))
        self.current_language = resolve_language(self.current_language_pref)
        app_inst = QApplication.instance()
        if app_inst is not None and not hasattr(app_inst, "_vano_translator"):
            install_translator(app_inst, self.current_language)

        self.setWindowTitle(self.tr("VANO v{version}").format(version=__version__))
        self.setWindowIcon(get_app_icon())
        self.resize(760, 640)
        self.setMinimumSize(680, 560)
        self.setObjectName("mainWindowWidget")

        # Configuração do tema (Padrão: Light Mode)
        salvo = self.settings.value("theme", "light")
        self.current_theme = "dark" if salvo == "dark" else "light"

        # Configuração do modo inicial (Vídeo ou Somente Áudio)
        formato_salvo = str(self.settings.value("output_format", "mp4")).lower()
        modo_salvo = str(self.settings.value("download_mode", "")).lower()
        if modo_salvo in ("video", "audio"):
            self.current_mode = modo_salvo
        else:
            self.current_mode = "audio" if formato_salvo in AUDIO_FORMATS else "video"

        self.worker = None
        self.media_info_worker = None
        self.update_checker = None
        self.update_downloader = None
        self.current_media_info = None
        self._analyzed_url = ""

        self._url_debounce_timer = QTimer(self)
        self._url_debounce_timer.setSingleShot(True)
        self._url_debounce_timer.setInterval(700)
        self._url_debounce_timer.timeout.connect(self._consultar_info_url)
        self.progress_dialog = None
        self._is_silent_update = False
        self._closing_pending = False
        self._startup_update_checked = False
        self._pending_update = None

        self.setup_ui()
        self.apply_theme()

        self.last_active_browser = None
        initial_hwnd = ctypes.windll.user32.GetForegroundWindow()
        self.last_active_browser = self._get_browser_from_hwnd(initial_hwnd)
        if not self.last_active_browser:
            self.last_active_browser = get_fallback_browser()

        self._setup_window_hook()

        # Agenda verificação silenciosa inicial após 3 segundos
        QTimer.singleShot(3000, self._verificar_atualizacao_automatica)

    def _verificar_atualizacao_automatica(self):
        if self._closing_pending:
            return
        if self._startup_update_checked:
            return
        if (self.update_checker and self.update_checker.isRunning()) or (
            self.update_downloader and self.update_downloader.isRunning()
        ):
            return

        self._startup_update_checked = True
        self.verificar_atualizacao(silencioso=True)

    def verificar_atualizacao(self, silencioso=False):
        if self._closing_pending:
            return
        if (self.update_checker and self.update_checker.isRunning()) or (
            self.update_downloader and self.update_downloader.isRunning()
        ):
            if not silencioso:
                QMessageBox.information(
                    self,
                    self.tr("Atualização"),
                    self.tr("Uma verificação ou download de atualização já está em andamento.")
                )
            return

        self._is_silent_update = silencioso
        self.update_checker = UpdateChecker(self)
        self.update_checker.update_available.connect(self._on_update_available)
        self.update_checker.no_update.connect(self._on_no_update)
        self.update_checker.error.connect(self._on_update_error)
        self.update_checker.start()

    def _on_update_available(self, version, notes, installer_url, checksum_url, api_sha256):
        if self._closing_pending:
            return

        if self.worker and self.worker.isRunning():
            self._pending_update = (version, notes, installer_url, checksum_url, api_sha256)
            return

        self._pending_update = None
        self._exibir_janela_atualizacao(version, notes, installer_url, checksum_url, api_sha256)

    def _exibir_janela_atualizacao(self, version, notes, installer_url, checksum_url, api_sha256):
        if self._closing_pending:
            return

        clean_remote_ver = version.lstrip("vV")
        clean_local_ver = __version__.lstrip("vV")
        summary = format_release_notes(notes, owner=GITHUB_OWNER, repo=GITHUB_REPO)

        msg = QMessageBox(self)
        msg.setWindowTitle(self.tr("Nova versão disponível"))
        msg.setIcon(QMessageBox.Information)
        msg.setTextFormat(Qt.PlainText)
        msg.setText(
            self.tr(
                "Uma nova versão do VANO está disponível!\n\n"
                "Versão atual: {local}\n"
                "Nova versão: {remote}\n\n"
                "O que mudou:\n{summary}\n\n"
                "Deseja atualizar agora?"
            ).format(local=clean_local_ver, remote=clean_remote_ver, summary=summary)
        )

        btn_atualizar = msg.addButton(self.tr("Baixar e instalar"), QMessageBox.AcceptRole)
        btn_depois = msg.addButton(self.tr("Lembrar mais tarde"), QMessageBox.RejectRole)
        msg.setDefaultButton(btn_atualizar)

        msg.exec()

        if msg.clickedButton() == btn_atualizar:
            self._iniciar_download_atualizacao(installer_url, checksum_url, api_sha256)

    def _on_no_update(self):
        if not self._is_silent_update and not self._closing_pending:
            QMessageBox.information(
                self,
                self.tr("Atualização"),
                self.tr("Você já está utilizando a versão mais recente (v{version}).").format(version=__version__)
            )

    def _on_update_error(self, err_msg):
        if self._closing_pending:
            return
        if not self._is_silent_update:
            QMessageBox.warning(self, self.tr("Verificação de atualização"), translate_core_message(err_msg))
        else:
            print(f"[Atualizador] Verificação silenciosa na inicialização ignorada: {err_msg}")

    def _iniciar_download_atualizacao(self, installer_url, checksum_url, api_sha256):
        temp_dir = tempfile.gettempdir()
        self.progress_dialog = QProgressDialog(
            self.tr("Baixando instalador da atualização..."),
            self.tr("Cancelar"),
            0, 100, self
        )
        self.progress_dialog.setWindowTitle(self.tr("Atualizando VANO"))
        self.progress_dialog.setWindowModality(Qt.WindowModal)
        self.progress_dialog.setAutoClose(False)
        self.progress_dialog.setAutoReset(False)
        self.progress_dialog.setValue(0)

        self.update_downloader = UpdateDownloader(
            installer_url,
            checksum_url,
            temp_dir,
            expected_digest=api_sha256,
            parent=self
        )
        self.update_downloader.progress.connect(self._on_update_download_progress)
        self.update_downloader.finished_download.connect(self._executar_instalador)
        self.update_downloader.error.connect(self._on_download_update_error)
        self.progress_dialog.canceled.connect(self.update_downloader.cancel)

        self.update_downloader.start()
        self.progress_dialog.show()

    def _on_update_download_progress(self, val):
        if not self.progress_dialog:
            return
        if val == 0 and self.progress_dialog.maximum() != 0:
            self.progress_dialog.setRange(0, 0)
        elif val > 0:
            if self.progress_dialog.maximum() == 0:
                self.progress_dialog.setRange(0, 100)
            self.progress_dialog.setValue(val)

    def _fechar_progress_dialog(self):
        if self.progress_dialog:
            try:
                self.progress_dialog.canceled.disconnect()
            except Exception:
                pass
            self.progress_dialog.close()
            self.progress_dialog = None

    def _on_download_update_error(self, err_msg):
        self._fechar_progress_dialog()
        if not self._closing_pending:
            QMessageBox.warning(self, self.tr("Atualização não concluída"), translate_core_message(err_msg))

    def _executar_instalador(self, installer_path):
        self._fechar_progress_dialog()
        if self._closing_pending:
            return

        try:
            os.startfile(installer_path)
            self.close()
        except Exception as e:
            QMessageBox.critical(
                self,
                self.tr("Erro ao iniciar instalador"),
                self.tr("Não foi possível iniciar o instalador da atualização:\n{err}").format(err=e)
            )

    def _setup_window_hook(self):
        self._win_event_proc = WINEVENTPROC(self._on_foreground_change)
        self._hook_id = ctypes.windll.user32.SetWinEventHook(
            EVENT_SYSTEM_FOREGROUND,
            EVENT_SYSTEM_FOREGROUND,
            0,
            self._win_event_proc,
            0,
            0,
            WINEVENT_OUTOFCONTEXT
        )

    def _on_foreground_change(self, hWinEventHook, event, hwnd, idObject, idChild, dwEventThread, dwmsEventTime):
        if event == EVENT_SYSTEM_FOREGROUND and hwnd:
            browser = self._get_browser_from_hwnd(hwnd)
            if browser and browser != self.last_active_browser:
                self.last_active_browser = browser

    def _get_browser_from_hwnd(self, hwnd):
        browser_map = {
            "chrome.exe": "chrome",
            "msedge.exe": "edge",
            "firefox.exe": "firefox",
            "brave.exe": "brave",
            "opera.exe": "opera",
            "vivaldi.exe": "vivaldi"
        }
        try:
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            pid = ctypes.c_ulong()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            process_handle = kernel32.OpenProcess(0x1000, False, pid.value)
            if process_handle:
                buffer = ctypes.create_unicode_buffer(260)
                size = ctypes.c_ulong(260)
                success = kernel32.QueryFullProcessImageNameW(process_handle, 0, buffer, ctypes.byref(size))
                kernel32.CloseHandle(process_handle)
                if success:
                    exe_name = os.path.basename(buffer.value).lower()
                    if exe_name in browser_map:
                        return browser_map[exe_name]
        except Exception:
            pass
        return None

    def _threads_ativas(self):
        ativas = []
        if self.worker and self.worker.isRunning():
            ativas.append(self.worker)
        if self.media_info_worker and self.media_info_worker.isRunning():
            ativas.append(self.media_info_worker)
        if self.update_checker and self.update_checker.isRunning():
            ativas.append(self.update_checker)
        if self.update_downloader and self.update_downloader.isRunning():
            ativas.append(self.update_downloader)
        return ativas

    def closeEvent(self, event: QCloseEvent):
        self._closing_pending = True
        self._fechar_progress_dialog()

        if self.worker and self.worker.isRunning():
            self.worker.cancelar()
        if self.media_info_worker and self.media_info_worker.isRunning():
            self.media_info_worker.cancel()
        if self.update_checker and self.update_checker.isRunning():
            self.update_checker.cancel()
        if self.update_downloader and self.update_downloader.isRunning():
            self.update_downloader.cancel()

        for t in self._threads_ativas():
            t.wait(150)

        restantes = self._threads_ativas()
        if restantes:
            event.ignore()
            self.setEnabled(False)
            self.aplicar_status("● Encerrando operações em segundo plano...", "aviso")
            for t in restantes:
                try:
                    t.finished.connect(self.close, Qt.UniqueConnection)
                except Exception:
                    pass
            return

        if hasattr(self, "_hook_id") and self._hook_id:
            ctypes.windll.user32.UnhookWinEvent(self._hook_id)
            self._hook_id = 0

        super().closeEvent(event)

    def set_mode(self, mode: str):
        if mode not in ("video", "audio"):
            mode = "video"
        self.current_mode = mode
        self.settings.setValue("download_mode", mode)

        palette = get_theme_palette(self.current_theme)
        if hasattr(self, "btn_mode_video") and hasattr(self, "btn_mode_audio"):
            is_vid = (mode == "video")
            self.btn_mode_video.setProperty("active", "true" if is_vid else "false")
            self.btn_mode_audio.setProperty("active", "false" if is_vid else "true")
            self.btn_mode_video.setIcon(get_video_icon("white" if is_vid else palette["text_secondary"], 16))
            self.btn_mode_audio.setIcon(get_audio_icon("white" if not is_vid else palette["text_secondary"], 16))
            self.btn_mode_video.style().unpolish(self.btn_mode_video)
            self.btn_mode_video.style().polish(self.btn_mode_video)
            self.btn_mode_audio.style().unpolish(self.btn_mode_audio)
            self.btn_mode_audio.style().polish(self.btn_mode_audio)

        self._popular_formatos()
        self._popular_qualidades()
        if hasattr(self, "_atualizar_opcoes_upscaling"):
            self._atualizar_opcoes_upscaling()

    def _popular_formatos(self):
        if not hasattr(self, "combo_formato"):
            return

        self.combo_formato.blockSignals(True)
        model = QStandardItemModel()
        palette = get_theme_palette(self.current_theme)
        doc_icon = get_document_icon(palette["accent_blue"], 16)

        def add_option(label, valor):
            item = QStandardItem(f" {label}")
            item.setData(valor, Qt.UserRole)
            item.setIcon(doc_icon)
            model.appendRow(item)

        if self.current_mode == "video":
            if hasattr(self, "lbl_formato"):
                self.lbl_formato.setText(self.tr("Formato de vídeo"))
            for fmt in ["MP4", "MKV", "WebM", "MOV", "AVI"]:
                add_option(self.tr("{fmt} (Vídeo)").format(fmt=fmt), fmt.lower())
            formato_salvo = str(self.settings.value("output_format", "mp4")).lower()
            if formato_salvo not in VIDEO_FORMATS:
                formato_salvo = "mp4"
        else:
            if hasattr(self, "lbl_formato"):
                self.lbl_formato.setText(self.tr("Formato de áudio"))
            for fmt in ["MP3", "M4A", "Opus", "WAV", "FLAC"]:
                label = (
                    self.tr("{fmt} (Lossless)").format(fmt=fmt)
                    if fmt in ("WAV", "FLAC")
                    else self.tr("{fmt} (Áudio)").format(fmt=fmt)
                )
                add_option(label, fmt.lower())
            formato_salvo = str(self.settings.value("output_format", "mp3")).lower()
            if formato_salvo not in AUDIO_FORMATS:
                formato_salvo = "mp3"

        self.combo_formato.setModel(model)

        idx_encontrado = -1
        for i in range(model.rowCount()):
            if model.item(i).data(Qt.UserRole) == formato_salvo:
                idx_encontrado = i
                break

        if idx_encontrado != -1:
            self.combo_formato.setCurrentIndex(idx_encontrado)
        else:
            self.combo_formato.setCurrentIndex(0)

        self.combo_formato.blockSignals(False)

    def _salvar_formato_escolhido(self):
        formato_atual = self.combo_formato.currentData(Qt.UserRole)
        if formato_atual:
            self.settings.setValue("output_format", formato_atual)
            if self.current_mode == "audio" and hasattr(self, "combo_qualidade"):
                self._popular_qualidades()

    def _popular_qualidades(self):
        if not hasattr(self, "combo_qualidade"):
            return

        self.combo_qualidade.blockSignals(True)
        model = QStandardItemModel()
        palette = get_theme_palette(self.current_theme)

        def add_opt(label, valor):
            item = QStandardItem(f" {label}")
            item.setData(valor, Qt.UserRole)
            model.appendRow(item)

        if self.current_mode == "video":
            if hasattr(self, "lbl_qualidade"):
                self.lbl_qualidade.setText(self.tr("Resolução"))
            if hasattr(self, "lbl_qualidade_icon"):
                self.lbl_qualidade_icon.setPixmap(get_quality_pixmap(palette["text_secondary"], 16))

            self.combo_qualidade.setEnabled(True)
            self.combo_qualidade.setToolTip(
                self.tr("Selecione a resolução máxima desejada para o download do vídeo.")
            )

            add_opt(self.tr("Melhor disponível (padrão)"), "best")

            if self.current_media_info and self.current_media_info.get("available_resolutions"):
                for key, label in self.current_media_info["available_resolutions"]:
                    add_opt(translate_resolution_label(key, label), key)
            else:
                for key, label in VIDEO_RESOLUTIONS[1:]:
                    add_opt(translate_resolution_label(key, label), key)

            qualidade_salva = str(self.settings.value("video_quality", "best"))

        else:
            if hasattr(self, "lbl_qualidade"):
                self.lbl_qualidade.setText(self.tr("Qualidade do áudio"))
            if hasattr(self, "lbl_qualidade_icon"):
                self.lbl_qualidade_icon.setPixmap(get_audio_pixmap(palette["text_secondary"], 16))

            fmt_atual = self.combo_formato.currentData(Qt.UserRole) or "mp3"
            if fmt_atual in ("wav", "flac"):
                add_opt(self.tr("Melhor qualidade (Lossless)"), "best")
                self.combo_qualidade.setEnabled(False)
                self.combo_qualidade.setToolTip(
                    self.tr("Formatos WAV e FLAC mantêm a integridade sem perdas (lossless) do áudio.")
                )
                qualidade_salva = "best"
            else:
                self.combo_qualidade.setEnabled(True)
                tooltip_txt = self.tr("Selecione a taxa de bits desejada para a extração do áudio.")
                if self.current_media_info and self.current_media_info.get("max_audio_bitrate"):
                    tooltip_txt += " " + self.tr("(Taxa nativa estimada da fonte: ~{abr} kbps)").format(
                        abr=self.current_media_info["max_audio_bitrate"]
                    )
                self.combo_qualidade.setToolTip(tooltip_txt)

                for key, label in AUDIO_BITRATES:
                    add_opt(translate_bitrate_label(key, label), key)

                qualidade_salva = str(self.settings.value("audio_quality", "best"))

        self.combo_qualidade.setModel(model)

        idx_encontrado = -1
        for i in range(model.rowCount()):
            if model.item(i).data(Qt.UserRole) == qualidade_salva:
                idx_encontrado = i
                break

        if idx_encontrado != -1:
            self.combo_qualidade.setCurrentIndex(idx_encontrado)
        else:
            self.combo_qualidade.setCurrentIndex(0)

        self.combo_qualidade.blockSignals(False)

    def _salvar_qualidade_escolhida(self):
        qualidade_atual = self.combo_qualidade.currentData(Qt.UserRole)
        if qualidade_atual:
            if self.current_mode == "video":
                self.settings.setValue("video_quality", qualidade_atual)
            else:
                self.settings.setValue("audio_quality", qualidade_atual)

    def _on_upscale_toggled(self, checked: bool):
        if hasattr(self, "combo_upscaling"):
            self.combo_upscaling.setEnabled(checked)
        if hasattr(self, "box_upscale_warning"):
            self.box_upscale_warning.setVisible(checked)
            if hasattr(self, "container_upscaling"):
                self.container_upscaling.adjustSize()

    def _atualizar_opcoes_upscaling(self):
        if not hasattr(self, "container_upscaling") or not hasattr(self, "combo_upscaling"):
            return

        if self.current_mode != "video" or not self.current_media_info:
            self.container_upscaling.hide()
            return

        max_h = self.current_media_info.get("max_height") or 0
        all_tiers = [
            (720, "720p", "720p (HD)"),
            (1080, "1080p", "1080p (Full HD)"),
            (1440, "1440p", "1440p (2K)"),
            (2160, "2160p", "2160p (4K)")
        ]
        # Permite apenas resoluções superiores à resolução original da mídia
        superior = [item for item in all_tiers if item[0] > max_h]

        if superior:
            self.combo_upscaling.blockSignals(True)
            self.combo_upscaling.clear()
            for _, key, label in superior:
                self.combo_upscaling.addItem(self.tr("Para: {label}").format(label=label), key)
            self.combo_upscaling.blockSignals(False)
            self.chk_upscaling.setChecked(False)
            self.combo_upscaling.setEnabled(False)
            self.container_upscaling.show()
        else:
            self.container_upscaling.hide()

    def _on_url_text_changed(self, text: str):
        # Ao alterar a URL, oculta temporariamente o seletor de qualidade, preview e upscaling
        if hasattr(self, "media_preview_card"):
            self.media_preview_card.clear_info()
        if hasattr(self, "subcard_qualidade"):
            self.subcard_qualidade.hide()
        if hasattr(self, "container_upscaling"):
            self.container_upscaling.hide()

        self.current_media_info = None
        self._analyzed_url = ""

        if self.media_info_worker and self.media_info_worker.isRunning():
            self.media_info_worker.cancel()
            self.media_info_worker = None

        url = text.strip()
        if len(url) > 10 and (url.startswith("http://") or url.startswith("https://")):
            self._url_debounce_timer.start()
        else:
            self._url_debounce_timer.stop()
            if not self.worker or not self.worker.isRunning():
                self.progress_bar.setRange(0, 100)
                self.progress_bar.setValue(0)
                self.lbl_stats.hide()
                self.aplicar_status(self.tr("● Pronto para baixar"), "normal")

    def _consultar_info_url(self):
        url = self.input_url.text().strip()
        if not url or len(url) <= 10 or not (url.startswith("http://") or url.startswith("https://")):
            return

        if self.media_info_worker and self.media_info_worker.isRunning():
            self.media_info_worker.cancel()
            self.media_info_worker = None

        # Indicador discreto de carregamento durante a análise
        self.aplicar_status(self.tr("● Analisando formatos disponíveis..."), "normal")
        self.lbl_stats.setText(self.tr("Identificando resoluções suportadas na página..."))
        self.lbl_stats.show()
        self.progress_bar.setRange(0, 0)

        browser_pref = self.settings.value("preferred_browser", "auto")
        chosen_browser = self.last_active_browser if browser_pref == "auto" else browser_pref

        self.media_info_worker = MediaInfoWorker(url, active_browser=chosen_browser)
        self.media_info_worker.info_ready.connect(self._on_media_info_ready)
        self.media_info_worker.error_signal.connect(self._on_media_info_error)
        self.media_info_worker.start()

    def _on_media_info_ready(self, info: dict):
        # Prevenção de race condition: ignora resultado se a URL atual for diferente da analisada
        current_url = self.input_url.text().strip()
        if info.get("url") and info["url"] != current_url:
            return

        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.lbl_stats.hide()

        self.current_media_info = info
        self._analyzed_url = current_url

        if hasattr(self, "media_preview_card"):
            self.media_preview_card.set_media_info(info)

        self._popular_qualidades()
        if hasattr(self, "combo_qualidade"):
            self.combo_qualidade.setCurrentIndex(0)
        if hasattr(self, "subcard_qualidade"):
            self.subcard_qualidade.show()

        self._atualizar_opcoes_upscaling()

        titulo = info.get("title", "")
        if titulo:
            trunc_title = (titulo[:42] + "...") if len(titulo) > 45 else titulo
            self.aplicar_status(self.tr("● Link identificado: {title}").format(title=trunc_title), "sucesso")
        else:
            self.aplicar_status(self.tr("● Pronto para baixar"), "normal")

    def _on_media_info_error(self, err_msg: str):
        # Se a análise falhar, encerra indicador discreto e informa o usuário sem bloquear
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.lbl_stats.hide()
        if hasattr(self, "media_preview_card"):
            self.media_preview_card.clear_info()
        if hasattr(self, "subcard_qualidade"):
            self.subcard_qualidade.hide()
        if hasattr(self, "container_upscaling"):
            self.container_upscaling.hide()
        self.aplicar_status(self.tr("● Não foi possível identificar as qualidades deste link."), "aviso")
        print(f"[MediaInfo] Consulta preliminar da URL: {err_msg}")

    def setup_ui(self):
        # Layout raiz horizontal: Barra Lateral (esquerda) + Área de Conteúdo (direita)
        root_layout = QHBoxLayout()
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # -------------------------------------------------------------
        # 1. BARRA LATERAL VERTICAL (ESQUERDA)
        # -------------------------------------------------------------
        self.sidebar_widget = QWidget()
        self.sidebar_widget.setObjectName("sidebarContainer")
        self.sidebar_widget.setFixedWidth(68)

        sidebar_layout = QVBoxLayout(self.sidebar_widget)
        sidebar_layout.setContentsMargins(12, 16, 12, 16)
        sidebar_layout.setSpacing(12)
        sidebar_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        self.btn_nav_home = SidebarNavButton(0, "home", self.tr("Início"), self)
        self.btn_nav_settings = SidebarNavButton(1, "settings", self.tr("Configurações"), self)
        self.btn_nav_info = SidebarNavButton(2, "info", self.tr("Informações"), self)

        self.btn_nav_home.clicked.connect(lambda: self._navegar_para(0))
        self.btn_nav_settings.clicked.connect(lambda: self._navegar_para(1))
        self.btn_nav_info.clicked.connect(lambda: self._navegar_para(2))

        sidebar_layout.addWidget(self.btn_nav_home)
        sidebar_layout.addWidget(self.btn_nav_settings)
        sidebar_layout.addWidget(self.btn_nav_info)
        sidebar_layout.addStretch()

        root_layout.addWidget(self.sidebar_widget)

        # -------------------------------------------------------------
        # 2. ÁREA DE CONTEÚDO COM FUNDO DE ONDA (DIREITA)
        # -------------------------------------------------------------
        self.bg_content_widget = ContentBackgroundWidget(self.current_theme, self)
        content_main_layout = QVBoxLayout(self.bg_content_widget)
        content_main_layout.setContentsMargins(28, 20, 28, 20)
        content_main_layout.setSpacing(16)

        # Cabeçalho Principal (Logo, Título, Subtítulo e Theme Toggle)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(14)

        # Ícone do aplicativo em destaque
        self.lbl_app_logo = QLabel()
        self.lbl_app_logo.setFixedSize(52, 52)
        self.lbl_app_logo.setPixmap(get_app_icon_pixmap(52))
        header_layout.addWidget(self.lbl_app_logo)

        # Título e Subtítulo
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.lbl_titulo = QLabel("VANO")
        self.lbl_titulo.setObjectName("headerTitle")
        self.lbl_subtitulo = QLabel(self.tr("Baixe vídeos e áudios de forma simples"))
        self.lbl_subtitulo.setObjectName("headerSubtitle")
        title_box.addWidget(self.lbl_titulo)
        title_box.addWidget(self.lbl_subtitulo)
        header_layout.addLayout(title_box)

        header_layout.addStretch()

        # Controle de alternância Light / Dark Mode
        self.theme_toggle = ThemeToggleWidget(self.current_theme, self)
        self.theme_toggle.theme_toggled.connect(self.set_theme)
        header_layout.addWidget(self.theme_toggle, 0, Qt.AlignVCenter)

        content_main_layout.addLayout(header_layout)

        # QStackedWidget para as 3 páginas da navegação
        self.stack = QStackedWidget()
        self.stack.addWidget(self._criar_pagina_home())
        self.stack.addWidget(self._criar_pagina_configuracoes())
        self.stack.addWidget(self._criar_pagina_informacoes())

        content_main_layout.addWidget(self.stack, 1)

        root_layout.addWidget(self.bg_content_widget, 1)
        self.setLayout(root_layout)

        # Preserva referência oculta ao QMenuBar para total retrocompatibilidade de testes
        self.menu_bar = QMenuBar(self)
        self.menu_bar.hide()

        # Ativa a visualização da página inicial
        self._navegar_para(0)

    def _criar_pagina_home(self) -> QWidget:
        return build_home_page(self)

    def _criar_pagina_configuracoes(self) -> QWidget:
        return build_settings_page(self)

    def _criar_pagina_informacoes(self) -> QWidget:
        return build_info_page(self)

    def _popular_idiomas(self):
        if not hasattr(self, "combo_language"):
            return
        self.combo_language.blockSignals(True)
        self.combo_language.clear()
        options = [
            (self.tr("Automático (Sistema)"), "system"),
            ("Português (Brasil)", "pt_BR"),
            ("English", "en"),
        ]
        for label, val in options:
            self.combo_language.addItem(label, val)

        pref = str(self.settings.value("language", "system"))
        idx = 0
        for i in range(self.combo_language.count()):
            if self.combo_language.itemData(i) == pref:
                idx = i
                break
        self.combo_language.setCurrentIndex(idx)
        self.combo_language.blockSignals(False)

    def _on_language_changed(self):
        if not hasattr(self, "combo_language"):
            return
        lang_pref = self.combo_language.currentData()
        if lang_pref:
            self.set_language(lang_pref)

    def set_language(self, lang_pref: str):
        if lang_pref not in ("system", "pt_BR", "en"):
            lang_pref = "system"
        self.current_language_pref = lang_pref
        self.current_language = resolve_language(lang_pref)
        self.settings.setValue("language", lang_pref)
        install_translator(QApplication.instance(), self.current_language)
        self.retranslate_ui()

    def retranslate_ui(self):
        self.setWindowTitle(self.tr("VANO v{version}").format(version=__version__))
        self.setWindowIcon(get_app_icon())
        if hasattr(self, "lbl_subtitulo"):
            self.lbl_subtitulo.setText(self.tr("Baixe vídeos e áudios de forma simples"))
        if hasattr(self, "btn_nav_home"):
            self.btn_nav_home.setToolTip(self.tr("Início"))
        if hasattr(self, "btn_nav_settings"):
            self.btn_nav_settings.setToolTip(self.tr("Configurações"))
        if hasattr(self, "btn_nav_info"):
            self.btn_nav_info.setToolTip(self.tr("Informações"))
        if hasattr(self, "theme_toggle"):
            self.theme_toggle.retranslate_ui()

        # Página Início
        if hasattr(self, "lbl_url"):
            self.lbl_url.setText(self.tr("URL do vídeo"))
        if hasattr(self, "input_url"):
            self.input_url.setPlaceholderText(self.tr("Cole aqui o link do vídeo..."))
        if hasattr(self, "btn_mode_video"):
            self.btn_mode_video.setText(self.tr("  Vídeo"))
        if hasattr(self, "btn_mode_audio"):
            self.btn_mode_audio.setText(self.tr("  Somente Áudio"))
        if hasattr(self, "lbl_pasta"):
            self.lbl_pasta.setText(self.tr("Pasta de destino"))
        if hasattr(self, "btn_escolher"):
            self.btn_escolher.setToolTip(self.tr("Selecionar pasta de destino"))
        if hasattr(self, "chk_upscaling"):
            self.chk_upscaling.setText(self.tr("Melhorar resolução (Upscaling)"))
        if hasattr(self, "lbl_upscale_info"):
            self.lbl_upscale_info.setToolTip(
                self.tr(
                    "O upscaling convencional aumenta a resolução utilizando o algoritmo Lanczos do FFmpeg.\n"
                    "Ele redimensiona a imagem preservando proporções para telas maiores, mas não recupera\n"
                    "detalhes que não foram capturados na gravação original."
                )
            )
        if hasattr(self, "lbl_warning_title"):
            self.lbl_warning_title.setText(self.tr("Atenção: processamento intenso"))
        if hasattr(self, "lbl_warning_body"):
            self.lbl_warning_body.setText(
                self.tr(
                    "O upscaling pode consumir bastante CPU, aumentar a temperatura do computador e "
                    "reduzir o desempenho de outros aplicativos. Em computadores mais modestos, vídeos "
                    "longos ou resoluções elevadas podem exigir bastante tempo de processamento."
                )
            )

        if hasattr(self, "btn_baixar"):
            state = self.btn_baixar.property("state")
            if state == "cancel":
                self.btn_baixar.setText(self.tr("CANCELAR") if self.btn_baixar.isEnabled() else self.tr("CANCELANDO..."))
            else:
                self.btn_baixar.setText(self.tr("Baixar"))

        if hasattr(self, "lbl_status") and not (self.worker and self.worker.isRunning()):
            if not self.current_media_info:
                self.lbl_status.setText(self.tr("● Pronto para baixar"))

        self._popular_formatos()
        self._popular_qualidades()
        self._atualizar_opcoes_upscaling()

        # Página Configurações
        if hasattr(self, "lbl_settings_title"):
            self.lbl_settings_title.setText(self.tr("Configurações"))
        if hasattr(self, "lbl_settings_subtitle"):
            self.lbl_settings_subtitle.setText(
                self.tr("Personalize as preferências de aparência, idioma, download e autenticação.")
            )
        if hasattr(self, "lbl_theme_title"):
            self.lbl_theme_title.setText(self.tr("Tema do aplicativo"))
        if hasattr(self, "lbl_theme_desc"):
            self.lbl_theme_desc.setText(self.tr("Alterne entre os modos Claro e Escuro."))
        if hasattr(self, "btn_tema_claro"):
            self.btn_tema_claro.setText(self.tr("Modo Claro"))
        if hasattr(self, "btn_tema_escuro"):
            self.btn_tema_escuro.setText(self.tr("Modo Escuro"))
        if hasattr(self, "lbl_lang_title"):
            self.lbl_lang_title.setText(self.tr("Idioma"))
        if hasattr(self, "lbl_lang_desc"):
            self.lbl_lang_desc.setText(self.tr("Escolha o idioma da interface ou siga o idioma do sistema."))
        if hasattr(self, "lbl_cookie_title"):
            self.lbl_cookie_title.setText(self.tr("Navegador para cookies"))
        if hasattr(self, "lbl_cookie_desc"):
            self.lbl_cookie_desc.setText(self.tr("Sessão utilizada para baixar mídias restritas."))
        if hasattr(self, "lbl_update_title"):
            self.lbl_update_title.setText(self.tr("Atualizações do sistema"))
        if hasattr(self, "lbl_update_desc"):
            self.lbl_update_desc.setText(self.tr("Verificação automática ativa a cada inicialização."))
        if hasattr(self, "btn_verificar_settings"):
            self.btn_verificar_settings.setText(self.tr("Verificar agora"))

        self._popular_idiomas()
        self._popular_navegadores()

        # Página Informações
        if hasattr(self, "lbl_info_app_desc"):
            self.lbl_info_app_desc.setText(
                self.tr("Baixe vídeos e áudios de múltiplos serviços com máxima facilidade.")
            )
        if hasattr(self, "badge_ver"):
            self.badge_ver.setText(self.tr("Versão {version}").format(version=__version__))
            self.badge_ver.setToolTip(self.tr("Versão instalada do VANO"))
        if hasattr(self, "lbl_tech_title"):
            self.lbl_tech_title.setText(self.tr("Créditos e Ferramentas Integradas"))
        if hasattr(self, "lbl_tech_ytdlp_desc"):
            self.lbl_tech_ytdlp_desc.setText(
                self.tr("Mecanismo open-source para extração e download de mídias de alta fidelidade.")
            )
        if hasattr(self, "lbl_tech_ffmpeg_desc"):
            self.lbl_tech_ffmpeg_desc.setText(
                self.tr("Processamento, conversão e mesclagem de áudio e vídeo embutidos.")
            )
        if hasattr(self, "lbl_links_title"):
            self.lbl_links_title.setText(self.tr("Projeto & Atualizações no GitHub"))
        if hasattr(self, "lbl_links_desc"):
            self.lbl_links_desc.setText(
                self.tr("Código-fonte oficial, notas de versão e links de suporte.")
            )
        if hasattr(self, "btn_repo"):
            self.btn_repo.setText(self.tr("Repositório no GitHub"))
        if hasattr(self, "btn_check_info"):
            self.btn_check_info.setText(self.tr("Verificar atualizações"))
        if hasattr(self, "lbl_licenses_title"):
            self.lbl_licenses_title.setText(self.tr("Licenças de terceiros"))
        if hasattr(self, "lbl_licenses_desc"):
            self.lbl_licenses_desc.setText(
                self.tr("O VANO é licenciado sob GPL-3.0-only e utiliza componentes de terceiros com licenças próprias.")
            )
        if hasattr(self, "btn_view_licenses"):
            self.btn_view_licenses.setText(self.tr("Ver licenças e avisos"))

    def _popular_navegadores(self):
        if not hasattr(self, "combo_browser"):
            return
        self.combo_browser.blockSignals(True)
        self.combo_browser.clear()
        browsers = [
            (self.tr("Automático (Navegador ativo)"), "auto"),
            ("Google Chrome", "chrome"),
            ("Microsoft Edge", "edge"),
            ("Mozilla Firefox", "firefox"),
            ("Brave", "brave"),
            ("Opera", "opera"),
            ("Vivaldi", "vivaldi")
        ]
        for label, val in browsers:
            self.combo_browser.addItem(label, val)

        salvo_b = self.settings.value("preferred_browser", "auto")
        for i in range(self.combo_browser.count()):
            if self.combo_browser.itemData(i) == salvo_b:
                self.combo_browser.setCurrentIndex(i)
                break
        self.combo_browser.blockSignals(False)

    def _salvar_navegador_preferido(self):
        val = self.combo_browser.currentData()
        if val:
            self.settings.setValue("preferred_browser", val)
            if val != "auto":
                self.last_active_browser = val

    def _navegar_para(self, index: int):
        self.stack.setCurrentIndex(index)
        self.btn_nav_home.set_theme_and_active(self.current_theme, index == 0)
        self.btn_nav_settings.set_theme_and_active(self.current_theme, index == 1)
        self.btn_nav_info.set_theme_and_active(self.current_theme, index == 2)

    def set_theme(self, theme_name: str):
        if theme_name not in ("light", "dark"):
            theme_name = "light"
        self.current_theme = theme_name
        self.settings.setValue("theme", theme_name)
        self.apply_theme()

    def apply_theme(self):
        # 1. Aplica o Stylesheet QSS completo
        self.setStyleSheet(get_theme_stylesheet(self.current_theme))

        # 2. Atualiza a onda decorativa de fundo
        if hasattr(self, "bg_content_widget"):
            self.bg_content_widget.set_theme(self.current_theme)

        # 3. Atualiza o controle ThemeToggle
        if hasattr(self, "theme_toggle"):
            self.theme_toggle.set_theme(self.current_theme)

        # 4. Atualiza os botões da barra lateral
        current_idx = self.stack.currentIndex() if hasattr(self, "stack") else 0
        if hasattr(self, "btn_nav_home"):
            self.btn_nav_home.set_theme_and_active(self.current_theme, current_idx == 0)
        if hasattr(self, "btn_nav_settings"):
            self.btn_nav_settings.set_theme_and_active(self.current_theme, current_idx == 1)
        if hasattr(self, "btn_nav_info"):
            self.btn_nav_info.set_theme_and_active(self.current_theme, current_idx == 2)

        # 5. Atualiza ícones dos botões e campos
        palette = get_theme_palette(self.current_theme)
        if hasattr(self, "lbl_pasta_icon"):
            self.lbl_pasta_icon.setPixmap(get_folder_pixmap(palette["text_secondary"], 16))
        if hasattr(self, "lbl_formato_icon"):
            self.lbl_formato_icon.setPixmap(get_document_pixmap(palette["text_secondary"], 16))
        if hasattr(self, "lbl_qualidade_icon"):
            if self.current_mode == "video":
                self.lbl_qualidade_icon.setPixmap(get_quality_pixmap(palette["text_secondary"], 16))
            else:
                self.lbl_qualidade_icon.setPixmap(get_audio_pixmap(palette["text_secondary"], 16))
        if hasattr(self, "btn_mode_video") and hasattr(self, "btn_mode_audio"):
            is_vid = (self.current_mode == "video")
            self.btn_mode_video.setProperty("active", "true" if is_vid else "false")
            self.btn_mode_audio.setProperty("active", "false" if is_vid else "true")
            self.btn_mode_video.setIcon(get_video_icon("white" if is_vid else palette["text_secondary"], 16))
            self.btn_mode_audio.setIcon(get_audio_icon("white" if not is_vid else palette["text_secondary"], 16))
            self.btn_mode_video.style().unpolish(self.btn_mode_video)
            self.btn_mode_video.style().polish(self.btn_mode_video)
            self.btn_mode_audio.style().unpolish(self.btn_mode_audio)
            self.btn_mode_audio.style().polish(self.btn_mode_audio)
        if hasattr(self, "btn_escolher"):
            self.btn_escolher.setIcon(get_folder_icon(palette["accent_blue"], 18))
        if hasattr(self, "action_link_icon"):
            self.action_link_icon.setIcon(get_link_icon(palette["text_muted"], 18))
        if hasattr(self, "btn_baixar") and self.btn_baixar.property("state") == "ready":
            self.btn_baixar.setIcon(get_download_button_icon("white", 18))
        if hasattr(self, "btn_tema_claro"):
            self.btn_tema_claro.setProperty("active", "true" if self.current_theme == "light" else "false")
            self.btn_tema_claro.style().unpolish(self.btn_tema_claro)
            self.btn_tema_claro.style().polish(self.btn_tema_claro)
        if hasattr(self, "btn_tema_escuro"):
            self.btn_tema_escuro.setProperty("active", "true" if self.current_theme == "dark" else "false")
            self.btn_tema_escuro.style().unpolish(self.btn_tema_escuro)
            self.btn_tema_escuro.style().polish(self.btn_tema_escuro)

        # 6. Atualiza cores de status e ícones auxiliares
        if hasattr(self, "media_preview_card"):
            self.media_preview_card.update_theme(self.current_theme)
        if hasattr(self, "lbl_upscale_info"):
            self.lbl_upscale_info.setPixmap(get_info_pixmap(palette["text_muted"], 15))
        if hasattr(self, "btn_tema_claro"):
            c_light = "#FFFFFF" if self.current_theme == "light" else palette["text_secondary"]
            self.btn_tema_claro.setIcon(get_sun_icon(c_light, 15))
        if hasattr(self, "btn_tema_escuro"):
            c_dark = "#FFFFFF" if self.current_theme == "dark" else palette["text_secondary"]
            self.btn_tema_escuro.setIcon(get_moon_icon(c_dark, 15))
        if hasattr(self, "btn_verificar_settings"):
            self.btn_verificar_settings.setIcon(get_refresh_icon(palette["text_secondary"], 15))
        if hasattr(self, "btn_repo"):
            self.btn_repo.setIcon(get_external_link_icon(palette["text_secondary"], 15))
        if hasattr(self, "btn_check_info"):
            self.btn_check_info.setIcon(get_refresh_icon(palette["text_secondary"], 15))
        if hasattr(self, "btn_view_licenses"):
            self.btn_view_licenses.setIcon(get_document_icon(palette["text_secondary"], 15))
        if hasattr(self, "lbl_warning_icon"):
            self.lbl_warning_icon.setPixmap(get_warning_pixmap(palette.get("warning_icon", "#D97706"), 16))

        if hasattr(self, "lbl_status"):
            self.aplicar_status(self.lbl_status.text(), "normal")

    def apply_stylesheet(self):
        """Método de retrocompatibilidade com versões anteriores."""
        self.apply_theme()

    def aplicar_status(self, mensagem, tipo="normal"):
        self.lbl_status.setText(mensagem)
        palette = get_theme_palette(self.current_theme)
        if tipo == "erro":
            color = palette["status_dot_error"]
        elif tipo == "sucesso":
            color = palette["status_dot_success"]
        elif tipo == "aviso":
            color = palette["status_dot_warning"]
        else:
            color = palette["status_dot_normal"]
        self.lbl_status.setStyleSheet(f"color: {color}; font-weight: 500;")

    def abrir_dialogo_licencas(self):
        dlg = LicensesDialog(theme=self.current_theme, parent=self)
        dlg.exec()

    def escolher_pasta(self):
        pasta_atual = self.input_pasta.text()
        nova_pasta = QFileDialog.getExistingDirectory(self, self.tr("Selecione a pasta"), pasta_atual)
        if nova_pasta:
            self.input_pasta.setText(nova_pasta)
            self.settings.setValue("download_folder", nova_pasta)

    def acao_botao_principal(self):
        if self.btn_baixar.property("state") == "ready" or not (self.worker and self.worker.isRunning()):
            self.iniciar_download()
        else:
            self.cancelar_download()

    def cancelar_download(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancelar()
            self.btn_baixar.setEnabled(False)
            self.btn_baixar.setText(self.tr("CANCELANDO..."))
            self.aplicar_status(self.tr("● Cancelando download. Aguarde..."), "aviso")

    def iniciar_download(self):
        url = self.input_url.text().strip()
        pasta = self.input_pasta.text().strip()
        formato = self.combo_formato.currentData(Qt.UserRole) or ("mp4" if self.current_mode == "video" else "mp3")
        qualidade = self.combo_qualidade.currentData(Qt.UserRole) or "best" if hasattr(self, "combo_qualidade") else "best"

        if not url:
            self.aplicar_status(self.tr("● Erro: A URL não pode estar vazia."), "erro")
            return
        if not pasta:
            self.aplicar_status(self.tr("● Erro: A pasta não pode estar vazia."), "erro")
            return

        self.settings.setValue("download_folder", pasta)
        self.settings.setValue("output_format", formato)
        self.settings.setValue("download_mode", self.current_mode)

        # Impede uso de informações de URL diferente da analisada
        if self.current_media_info and hasattr(self, "_analyzed_url") and self._analyzed_url != url:
            self.current_media_info = None

        v_quality = qualidade if self.current_mode == "video" else "best"
        a_quality = qualidade if self.current_mode == "audio" else "best"

        # Coleta parâmetro de Upscaling se ativado pelo usuário
        upscale_target = None
        if (self.current_mode == "video" and hasattr(self, "chk_upscaling") and
            self.chk_upscaling.isChecked() and hasattr(self, "container_upscaling") and
            not self.container_upscaling.isHidden()):
            upscale_target = self.combo_upscaling.currentData(Qt.UserRole)

        if self.current_mode == "video":
            self.settings.setValue("video_quality", v_quality)
        else:
            self.settings.setValue("audio_quality", a_quality)

        self.combo_formato.setEnabled(False)
        if hasattr(self, "combo_qualidade"):
            self.combo_qualidade.setEnabled(False)
        if hasattr(self, "chk_upscaling"):
            self.chk_upscaling.setEnabled(False)
        if hasattr(self, "combo_upscaling"):
            self.combo_upscaling.setEnabled(False)
        if hasattr(self, "btn_mode_video"):
            self.btn_mode_video.setEnabled(False)
        if hasattr(self, "btn_mode_audio"):
            self.btn_mode_audio.setEnabled(False)
        self.btn_escolher.setEnabled(False)

        self.btn_baixar.setText(self.tr("CANCELAR"))
        self.btn_baixar.setIcon(QIcon())
        self.btn_baixar.setProperty("state", "cancel")
        self.btn_baixar.style().unpolish(self.btn_baixar)
        self.btn_baixar.style().polish(self.btn_baixar)

        self.aplicar_status(self.tr("● Iniciando requisição..."), "normal")
        self.progress_bar.setRange(0, 0)
        self.lbl_percent.setText("0%")
        self.lbl_stats.hide()

        # Determina navegador ativo de acordo com as preferências do usuário
        browser_pref = self.settings.value("preferred_browser", "auto")
        chosen_browser = self.last_active_browser if browser_pref == "auto" else browser_pref

        self.worker = DownloadWorker(
            url,
            pasta,
            output_format=formato,
            active_browser=chosen_browser,
            video_quality=v_quality,
            audio_quality=a_quality,
            upscale_quality=upscale_target
        )
        self.worker.progress_signal.connect(self.atualizar_progresso)
        self.worker.finished_signal.connect(self.finalizar_download)
        self.worker.start()

    def atualizar_progresso(self, dados):
        status = dados.get("status")
        if status == "extracting":
            self.aplicar_status(self.tr("● Analisando o link..."), "normal")
            self.lbl_stats.setText(self.tr("Descobrindo informações da página..."))
            self.lbl_stats.show()
            self.progress_bar.setRange(0, 0)
        elif status == "downloading":
            self.aplicar_status(self.tr("● Baixando..."), "normal")
            self.progress_bar.setRange(0, 100)
            percent_val = int(dados["percent"])
            self.progress_bar.setValue(percent_val)
            self.lbl_percent.setText(f"{percent_val}%")
            if dados.get("update_text"):
                self.lbl_stats.setText(dados["text"])
                self.lbl_stats.show()
        elif status == "processing":
            acao = translate_core_message(dados.get("action", "Mesclando e convertendo mídia..."))
            self.aplicar_status(self.tr("● Processando arquivo final (pode levar alguns instantes)..."), "normal")
            self.lbl_stats.setText(acao)
            self.lbl_stats.show()
            self.progress_bar.setRange(0, 0)

    def finalizar_download(self, status, mensagem):
        self.btn_baixar.setText(self.tr("Baixar"))
        self.btn_baixar.setProperty("state", "ready")
        self.btn_baixar.style().unpolish(self.btn_baixar)
        self.btn_baixar.style().polish(self.btn_baixar)
        self.btn_baixar.setIcon(get_download_button_icon("white", 18))
        self.btn_baixar.setEnabled(True)
        self.combo_formato.setEnabled(True)
        if hasattr(self, "combo_qualidade"):
            fmt = self.combo_formato.currentData(Qt.UserRole) or ""
            if self.current_mode == "audio" and fmt in ("wav", "flac"):
                self.combo_qualidade.setEnabled(False)
            else:
                self.combo_qualidade.setEnabled(True)
        if hasattr(self, "btn_mode_video"):
            self.btn_mode_video.setEnabled(True)
        if hasattr(self, "btn_mode_audio"):
            self.btn_mode_audio.setEnabled(True)
        if hasattr(self, "chk_upscaling"):
            self.chk_upscaling.setEnabled(True)
        if hasattr(self, "combo_upscaling") and hasattr(self, "chk_upscaling"):
            self.combo_upscaling.setEnabled(self.chk_upscaling.isChecked())
        self.btn_escolher.setEnabled(True)
        self.progress_bar.setRange(0, 100)

        if status == "sucesso":
            self.aplicar_status(self.tr("● Download concluído com sucesso!"), "sucesso")
            self.progress_bar.setValue(100)
            self.lbl_percent.setText("100%")
            self.lbl_stats.setText(self.tr("Processo finalizado."))
            self.input_url.clear()
        elif status == "cancelado":
            self.aplicar_status(self.tr("● Download cancelado."), "aviso")
            self.progress_bar.setValue(0)
            self.lbl_percent.setText("0%")
            self.lbl_stats.hide()
        else:
            translated_err = translate_core_message(mensagem)
            self.aplicar_status(self.tr("● Erro: {message}").format(message=translated_err), "erro")
            self.progress_bar.setValue(0)
            self.lbl_percent.setText("0%")
            self.lbl_stats.hide()

        # Se houver atualização pendente detectada durante o download de mídia, apresenta agora
        if self._pending_update and not self._closing_pending:
            update_data = self._pending_update
            self._pending_update = None
            self._exibir_janela_atualizacao(*update_data)
