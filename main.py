import ctypes
import pathlib
import sys
from PySide6.QtCore import QSettings, QUrl
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtWidgets import QApplication

from i18n import install_translator, resolve_language
from ui.icons import get_app_icon
from ui_qml.bridge import VanoQmlBridge

WINDOWS_APP_USER_MODEL_ID = "VANO.VideoDownloader.Desktop"


def _set_windows_app_user_model_id() -> None:
    """Define explicitamente o AppUserModelID no Windows para que a barra de tarefas
    exiba o ícone oficial do VANO sem herdar python.exe ou cache legado."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                WINDOWS_APP_USER_MODEL_ID
            )
        except Exception:
            pass


def _get_base_dir() -> pathlib.Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return pathlib.Path(sys._MEIPASS)
    return pathlib.Path(__file__).resolve().parent


def main():
    _set_windows_app_user_model_id()

    if "--legacy-ui" in sys.argv:
        from ui.main_window import MainWindow

        app = QApplication(sys.argv)
        app_icon = get_app_icon()
        app.setWindowIcon(app_icon)
        settings = QSettings("VideoDownloaderApp", "VideoDownloader")
        install_translator(app, resolve_language(str(settings.value("language", "system"))))
        window = MainWindow()
        window.setWindowIcon(app_icon)
        window.show()
        sys.exit(app.exec())

    QQuickStyle.setStyle("Basic")
    app = QApplication(sys.argv)
    app_icon = get_app_icon()
    app.setWindowIcon(app_icon)

    settings = QSettings("VideoDownloaderApp", "VideoDownloader")
    lang_pref = str(settings.value("language", "system"))
    install_translator(app, resolve_language(lang_pref))

    bridge = VanoQmlBridge()
    app.aboutToQuit.connect(bridge.shutdown)

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("vanoBridge", bridge)

    qml_file = _get_base_dir() / "ui_qml" / "main.qml"
    engine.load(QUrl.fromLocalFile(str(qml_file)))

    if not engine.rootObjects():
        sys.exit(1)

    for root_obj in engine.rootObjects():
        if hasattr(root_obj, "setIcon"):
            root_obj.setIcon(app_icon)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
