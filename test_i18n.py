import sys
import unittest
from unittest.mock import patch

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication

from i18n import (
    resolve_language, install_translator, get_translations_dir,
    translate_core_message
)
from ui.main_window import MainWindow


app = QApplication.instance() or QApplication(sys.argv)


class TestI18n(unittest.TestCase):
    def setUp(self):
        self.settings = QSettings("VideoDownloaderApp", "VideoDownloader")
        self.original_lang = self.settings.value("language", None)
        self.settings.setValue("language", "pt_BR")
        with patch.object(MainWindow, "_setup_window_hook"):
            self.win = MainWindow()

    def tearDown(self):
        self.win.close()
        if self.original_lang is not None:
            self.settings.setValue("language", self.original_lang)
        else:
            self.settings.remove("language")
        install_translator(app, resolve_language(str(self.settings.value("language", "system"))))

    def test_qm_files_exist(self):
        tdir = get_translations_dir()
        self.assertTrue((tdir / "vano_pt_BR.qm").exists())
        self.assertTrue((tdir / "vano_en.qm").exists())

    def test_system_language_resolution(self):
        self.assertEqual(resolve_language("system", "pt_BR"), "pt_BR")
        self.assertEqual(resolve_language("system", "pt_PT"), "pt_BR")
        self.assertEqual(resolve_language("system", "en_US"), "en")
        self.assertEqual(resolve_language("system", "fr_FR"), "en")
        self.assertEqual(resolve_language("pt_BR", "en_US"), "pt_BR")
        self.assertEqual(resolve_language("en", "pt_BR"), "en")

    def test_runtime_language_switch_and_persistence(self):
        # Muda para Inglês em runtime
        self.win.set_language("en")
        self.assertEqual(self.settings.value("language"), "en")
        self.assertEqual(self.win.current_language, "en")
        self.assertEqual(self.win.btn_baixar.text(), "Download")
        self.assertEqual(self.win.input_url.placeholderText(), "Paste the video link here...")
        self.assertEqual(self.win.lbl_settings_title.text(), "Settings")
        self.assertEqual(self.win.btn_tema_claro.text(), "Light Mode")
        self.assertEqual(self.win.lbl_licenses_title.text(), "Third-party licenses")

        # Seleciona formato MP4 e verifica que UserRole permanece estável
        fmt_idx = self.win.combo_formato.currentIndex()
        self.assertEqual(self.win.combo_formato.itemData(fmt_idx, Qt.UserRole), "mp4")

        # Volta para Português em runtime
        self.win.set_language("pt_BR")
        self.assertEqual(self.settings.value("language"), "pt_BR")
        self.assertEqual(self.win.btn_baixar.text(), "Baixar")
        self.assertEqual(self.win.input_url.placeholderText(), "Cole aqui o link do vídeo...")
        self.assertEqual(self.win.lbl_settings_title.text(), "Configurações")
        self.assertEqual(self.win.btn_tema_claro.text(), "Modo Claro")
        self.assertEqual(self.win.lbl_licenses_title.text(), "Licenças de terceiros")

    def test_language_restored_on_reopen(self):
        self.settings.setValue("language", "en")
        install_translator(app, "en")
        with patch.object(MainWindow, "_setup_window_hook"):
            win2 = MainWindow()
            self.assertEqual(win2.btn_baixar.text(), "Download")
            self.assertEqual(win2.lbl_settings_title.text(), "Settings")
            win2.close()

    def test_video_metadata_not_translated(self):
        self.win.set_language("en")
        self.win.input_url.setText("https://www.youtube.com/watch?v=test1234567")
        self.win._on_media_info_ready({
            "sucesso": True,
            "url": "https://www.youtube.com/watch?v=test1234567",
            "title": "Vídeo Original em Português - Teste",
            "duration": 65,
            "extractor": "youtube",
            "available_resolutions": [("best", "Melhor disponível (padrão)"), ("1080p", "1080p (Full HD)")],
            "max_height": 1080,
            "max_audio_bitrate": 128,
        })
        self.assertEqual(self.win.media_preview_card.lbl_title.text(), "Vídeo Original em Português - Teste")
        self.assertIn("Link identified:", self.win.lbl_status.text())

    def test_core_messages_translated(self):
        install_translator(app, "en")
        self.assertEqual(
            translate_core_message("Este vídeo é privado."),
            "This video is private."
        )
        self.assertEqual(
            translate_core_message("Extraindo e convertendo áudio para MP3..."),
            "Extracting and converting audio to MP3..."
        )
        install_translator(app, "pt_BR")
        self.assertEqual(
            translate_core_message("Este vídeo é privado."),
            "Este vídeo é privado."
        )


if __name__ == "__main__":
    unittest.main()
