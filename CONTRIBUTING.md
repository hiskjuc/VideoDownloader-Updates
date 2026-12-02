# Contributing to VANO

Thank you for your interest in contributing to VANO!

## Local Development Setup (Windows x64)

1. Ensure **Python 3.10+** (tested on Python 3.14, 64-bit) and **Git** are installed.
2. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Place the BtbN `win64-gpl-shared 9.0` FFmpeg binaries in the project root (preserving both executables and all 7 shared DLLs — see [third_party/ffmpeg/README.md](third_party/ffmpeg/README.md)):
   - `ffmpeg.exe` and `ffprobe.exe`
   - `avcodec-63.dll`, `avdevice-63.dll`, `avfilter-12.dll`, `avformat-63.dll`, `avutil-61.dll`, `swresample-7.dll`, `swscale-10.dll`
5. Run the application:
   ```powershell
   python main.py
   ```
   *(The official UI lives in `ui_qml/` with `ui_qml/bridge.py`; pass `--legacy-ui` only to inspect the legacy QtWidgets fallback in `ui/`.)*

## Frontend Architecture (`ui_qml/`)

- `ui_qml/main.qml` — Main `ApplicationWindow`, navigation rail, and runtime language/theme bindings.
- `ui_qml/bridge.py` — `VanoQmlBridge` connecting QML properties/slots to `downloader.py`, `updater.py`, `i18n.py`, and `QSettings`.
- `ui_qml/theme/VanoTheme.qml` — Light/Dark design tokens for the VANO Balanced Ribbon palette.
- `ui_qml/components/`, `ui_qml/pages/`, `ui_qml/dialogs/` — Reusable QML components, pages, and dialogs (`UpdateDialog`, `LicensesDialog`).

## Running Tests

Run the full automated test suite (general + QML/UI tests) before submitting any changes:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s . -p "test_*.py"
```

To run the QML frontend suite explicitly:

```powershell
.\.venv\Scripts\python.exe -m unittest test_qml_frontend.py -v
```

## Updating Translations (Qt Linguist)

1. Extract updated strings from Python (`i18n.py`, `ui_qml/bridge.py`, legacy `ui/`) and QML (`ui_qml/`) into `.ts` files:
   ```powershell
   .\.venv\Scripts\pyside6-lupdate.exe i18n.py ui_qml\bridge.py ui_qml\main.qml ui_qml\pages\HomePage.qml ui_qml\pages\SettingsPage.qml ui_qml\pages\InfoPage.qml ui_qml\dialogs\UpdateDialog.qml ui_qml\dialogs\LicensesDialog.qml ui_qml\components\MediaPreviewCard.qml ui\main_window.py ui\widgets.py ui\pages\home_page.py ui\pages\settings_page.py ui\pages\info_page.py -ts translations\vano_pt_BR.ts translations\vano_en.ts
   ```
2. Edit translations in `translations/*.ts` and compile `.qm` binaries:
   ```powershell
   .\.venv\Scripts\pyside6-lrelease.exe translations\vano_pt_BR.ts -qm translations\vano_pt_BR.qm
   .\.venv\Scripts\pyside6-lrelease.exe translations\vano_en.ts -qm translations\vano_en.qm
   ```

## Packaging (PyInstaller ONEDIR + Inno Setup)

1. Build the ONEDIR bundle:
   ```powershell
   .\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm VideoDownloader.spec
   ```
2. Compile the Windows x64 installer with Inno Setup (`ISCC.exe`):
   ```powershell
   ISCC.exe installer\VideoDownloader.iss
   ```

## License

VANO's own source code is licensed under **GPL-3.0-only** (see [LICENSE](LICENSE)). Third-party dependencies keep their respective licenses documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [LICENSES/](LICENSES/). All contributions submitted to this repository must be compatible with `GPL-3.0-only`.
