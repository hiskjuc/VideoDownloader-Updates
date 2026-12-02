# Changelog

All notable changes to this project are documented in this file.

## [1.4.0] - 2026-11-27
### Added
- **Qt Quick (QML) Official Frontend:** Complete UI rebuild on `PySide6` + `Qt Quick (QML)` with GPU-accelerated rendering, responsive layouts (`680×560` to `1920×1080`, DPI `100%–150%`), and `--legacy-ui` fallback flag.
- **VANO Balanced Ribbon Identity & Design System:** Official purple palette (`#5B21B6`, `#7C3AED`, `#A78BFA`), `VanoTheme.qml`, custom shared components (`VanoButton`, `VanoTextField`, `VanoComboBox`, `VanoCard`, `VanoProgressBar`, `VanoSwitch`, `VanoDialog`, `VanoNotification`, `MediaPreviewCard`), and multi-resolution `.ico` (`16×16`–`256×256`).
- **Internationalization (PT-BR / EN):** Automatic system locale detection, manual selector in Settings, `QSettings` persistence, and instant runtime switching without restart.
- **Integrated Updater & Licenses Viewer:** Native QML `UpdateDialog` and `LicensesDialog` displaying `GPL-3.0-only` license and `THIRD_PARTY_NOTICES.md` / `LICENSES/`.
- **Bilingual Documentation:** `README.md` (EN), `README.pt-BR.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `assets/brand/README.md`, and real QML screenshots in `docs/screenshots/qml-final/`.

## [1.3.0] - 2026-11-02
### Added
- Video resolution selector (`2160p`, `1440p`, `1080p`, `720p`, `480p`, `360p`, `best`) and audio quality/bitrate selector (`320k`–`96k`, lossless).
- Dynamic URL pre-analysis showing only resolutions actually available for each link.
- Optional FFmpeg Lanczos video upscaling with a non-intrusive high-CPU warning banner.
### Changed
- Collision-safe atomic file publishing (`file (1).ext`, `file (2).ext`) preventing overwrites.
- Resilient browser cookie handling with automatic fallback without cookies on locked databases.

## [1.2.1] - 2026-10-30
### Fixed
- Fixed missing `QIcon` import in `ui/main_window.py` that prevented downloads from starting.
- Added defensive exception handling inside `DownloadWorker`.

## [1.2.0] - 2026-10-30
### Added
- Modernized desktop UI with sidebar navigation, Light/Dark mode toggle, and SVG icons.

## [1.1.0] - 2026-10-30
### Added
- Built-in GitHub Releases update checker and downloader with strict HTTPS redirect and SHA-256 verification.

## [1.0.0] - 2026-10-18
### Added
- Initial Windows release with yt-dlp and bundled FFmpeg support.
