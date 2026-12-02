import pathlib
import sys
import unittest
from unittest.mock import patch

from PySide6.QtCore import QSettings, QUrl
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtWidgets import QApplication

from ui_qml.bridge import VanoQmlBridge
from version import __version__

app = QApplication.instance() or QApplication(sys.argv)


class TestQmlFrontend(unittest.TestCase):
    def setUp(self):
        self.settings = QSettings("VideoDownloaderApp", "VideoDownloader")
        self.orig = {
            k: self.settings.value(k, None)
            for k in ("theme", "language", "preferred_browser", "dest_folder", "output_format", "download_mode")
        }
        self.settings.setValue("download_mode", "video")
        self.settings.setValue("output_format", "mp4")
        self.bridge = VanoQmlBridge()

    def tearDown(self):
        self.bridge.shutdown()
        for k, v in self.orig.items():
            if v is not None:
                self.settings.setValue(k, v)
            else:
                self.settings.remove(k)

    def test_qml_engine_loads_all_pages_without_warnings(self):
        QQuickStyle.setStyle("Basic")
        engine = QQmlApplicationEngine()
        warnings = []
        engine.warnings.connect(lambda ws: warnings.extend([w.toString() for w in ws]))
        engine.rootContext().setContextProperty("vanoBridge", self.bridge)
        qml_path = pathlib.Path(__file__).resolve().parent / "ui_qml" / "main.qml"
        engine.load(QUrl.fromLocalFile(str(qml_path)))
        self.assertEqual(len(warnings), 0, f"QML warnings: {warnings}")
        self.assertEqual(len(engine.rootObjects()), 1)
        win = engine.rootObjects()[0]
        self.assertEqual(win.property("title"), f"VANO v{__version__}")
        win.close()

    def test_version_and_brand_assets_exposed(self):
        self.assertEqual(self.bridge.appVersion, __version__)
        self.assertTrue(self.bridge.brandSymbolUrl.endswith("vano-symbol.svg"))
        self.assertTrue(self.bridge.logoHorizontalLightUrl.endswith("vano-logo-horizontal-hires.png"))
        self.assertTrue(self.bridge.logoHorizontalDarkUrl.endswith("vano-logo-dark-hires.png"))

    def test_theme_and_language_persistence(self):
        self.bridge.setDark(False)
        self.assertFalse(self.bridge.isDark)
        self.assertEqual(self.settings.value("theme"), "light")

        self.bridge.setLanguage("en")
        self.assertEqual(self.bridge.language, "en")
        self.assertEqual(self.bridge.t("download_btn"), "Download")
        self.assertEqual(self.settings.value("language"), "en")

        self.bridge.setLanguage("pt_BR")
        self.assertEqual(self.bridge.language, "pt_BR")
        self.assertEqual(self.bridge.t("download_btn"), "Baixar")

    def test_browser_cookie_preference_persists(self):
        self.bridge.setPreferredBrowser("firefox")
        self.assertEqual(self.bridge.preferredBrowser, "firefox")
        self.assertEqual(self.settings.value("preferred_browser"), "firefox")

    def test_upscaling_options_and_license_docs(self):
        self.bridge._on_info_ready({
            "sucesso": True,
            "title": "Sample 720p Video",
            "extractor": "youtube",
            "duration": 90,
            "max_height": 720,
            "available_resolutions": [("720p", "720p (HD)"), ("360p", "360p")],
        })
        self.assertTrue(self.bridge.upscaleAvailable)
        ids = [o["id"] for o in self.bridge.upscaleOptions]
        self.assertEqual(ids, ["1080p", "1440p", "2160p"])
        self.bridge.setUpscaleEnabled(True)
        self.assertTrue(self.bridge.upscaleEnabled)

        self.assertGreaterEqual(len(self.bridge.licenseDocs), 4)
        first_doc = self.bridge.readLicenseDoc(0)
        self.assertIn("Third-Party Notices", first_doc)

    def test_invalid_url_sets_error_state(self):
        self.bridge.setUrl("not-a-url")
        self.bridge.analyzeUrl()
        self.assertEqual(self.bridge.downloadState, "error")
        self.assertTrue(len(self.bridge.errorMessage) > 0)

    def test_format_and_mode_persistence_compatibility(self):
        self.bridge.setMode("audio")
        self.bridge.setSelectedFormat("flac")
        self.assertEqual(self.settings.value("download_mode"), "audio")
        self.assertEqual(self.settings.value("output_format"), "flac")

        b2 = VanoQmlBridge()
        self.assertEqual(b2.mode, "audio")
        self.assertEqual(b2.selectedFormat, "flac")
        b2.shutdown()

    def test_updater_bridge_signals_and_state(self):
        self.bridge._on_update_available(
            "v1.4.0",
            "https://github.com/hiskjuc/VideoDownloader-Updates/releases/download/v1.4.0/VideoDownloader_Setup.exe",
            "https://github.com/hiskjuc/VideoDownloader-Updates/releases/download/v1.4.0/checksums.txt",
            "- New QML frontend\n- Bug fixes",
            "a" * 64,
        )
        self.assertTrue(self.bridge.updateAvailable)
        self.assertEqual(self.bridge.updateRemoteVersion, "1.4.0")
        self.assertIn("New QML frontend", self.bridge.updateNotes)

    def test_combobox_popups_render_option_labels_and_window_icon(self):
        from PySide6.QtCore import QPoint, Qt
        from PySide6.QtTest import QTest
        from main import WINDOWS_APP_USER_MODEL_ID, _set_windows_app_user_model_id
        from ui.icons import get_app_icon

        _set_windows_app_user_model_id()
        self.assertEqual(WINDOWS_APP_USER_MODEL_ID, "VANO.VideoDownloader.Desktop")
        if sys.platform == "win32":
            import ctypes
            appid_ptr = ctypes.c_wchar_p()
            hr = ctypes.windll.shell32.GetCurrentProcessExplicitAppUserModelID(ctypes.byref(appid_ptr))
            self.assertEqual(hr, 0)
            self.assertEqual(appid_ptr.value, "VANO.VideoDownloader.Desktop")

        iss_text = (pathlib.Path(__file__).resolve().parent / "installer" / "VideoDownloader.iss").read_text(encoding="utf-8")
        self.assertGreaterEqual(iss_text.count('AppUserModelID: "VANO.VideoDownloader.Desktop"'), 2)
        self.assertIn('IconFilename: "{app}\\vano-app-icon.ico"', iss_text)

        QQuickStyle.setStyle("Basic")
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("vanoBridge", self.bridge)
        qml_path = pathlib.Path(__file__).resolve().parent / "ui_qml" / "main.qml"
        engine.load(QUrl.fromLocalFile(str(qml_path)))
        win = engine.rootObjects()[0]
        app_icon = get_app_icon()
        win.setIcon(app_icon)
        self.assertFalse(win.icon().isNull())

        # Navigate to SettingsPage and open the Language VanoComboBox
        win.setProperty("activeTab", 1)
        QTest.qWait(100)

        combos = []

        def walk(item):
            if "VanoComboBox" in item.metaObject().className() and item.isVisible():
                combos.append(item)
            for ch in item.childItems():
                walk(ch)

        walk(win.contentItem())
        self.assertGreaterEqual(len(combos), 2)

        for combo in combos:
            pt = combo.mapToScene(QPoint(int(combo.width() / 2), int(combo.height() / 2))).toPoint()
            QTest.mouseClick(win, Qt.LeftButton, Qt.NoModifier, pt)
            QTest.qWait(120)

            # Inspect rendered ItemDelegates directly inside popupListView.contentItem
            lv = combo.property("popupListView")
            self.assertIsNotNone(lv)
            lv_content = lv.property("contentItem")
            delegate_texts = []
            for del_item in lv_content.childItems():
                ci = del_item.property("contentItem")
                if ci is not None:
                    txt = ci.property("text")
                    if isinstance(txt, str) and txt.strip():
                        delegate_texts.append(txt.strip())

            model = combo.property("model")
            expected_labels = [entry["label"] for entry in model]
            self.assertEqual(sorted(delegate_texts), sorted(expected_labels))

            QTest.keyClick(win, Qt.Key_Escape)
            QTest.qWait(80)

        win.close()


if __name__ == "__main__":
    unittest.main()
