<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/png/vano-logo-dark-hires.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/png/vano-logo-horizontal-hires.png">
    <img src="assets/brand/png/vano-logo-horizontal-hires.png" alt="VANO" width="320">
  </picture>
</p>

<p align="center">
  <img src="assets/brand/png/scales-symbol/vano-symbol-32px.png" alt="VANO Balanced Ribbon Symbol" width="24" height="24" align="absmiddle">
  &nbsp;<strong>Download your favorite videos and audio effortlessly.</strong>
  <br>
  A clean, modern Windows x64 desktop application powered by Python, PySide6 (Qt Quick / QML), yt-dlp, and FFmpeg.
</p>

<p align="center">
  <a href="README.pt-BR.md">Português (Brasil)</a>
  ·
  <a href="CHANGELOG.md">Changelog</a>
  ·
  <a href="https://github.com/hiskjuc/VideoDownloader-Updates/releases">Releases</a>
</p>

<p align="center">
  <a href="https://github.com/hiskjuc/VideoDownloader-Updates/releases/latest/download/VideoDownloader_Setup.exe">
    <img src="https://img.shields.io/badge/Windows-Download%20Installer-7C3AED?style=for-the-badge&logo=windows&logoColor=white" alt="Download for Windows">
  </a>
</p>

---

## Screenshots

| Light Mode | Dark Mode |
| :---: | :---: |
| ![VANO Light Mode](docs/screenshots/qml-final/home-empty-light-en.png) | ![VANO Dark Mode](docs/screenshots/qml-final/home-empty-dark-en.png) |

| Settings (Dark EN) | About & Licensing |
| :---: | :---: |
| ![VANO Settings](docs/screenshots/qml-final/settings-dark-en.png) | ![VANO About](docs/screenshots/qml-final/info-dark.png) |

---

## Features (Windows x64)

- **Smart Link Analysis:** Automatically inspects pasted URLs and displays a media preview card with original title, platform, and duration alongside real available resolutions.
- **Video & Audio Modes:** Download videos (`MP4`, `MKV`, `WebM`, `MOV`, `AVI`) up to `2160p (4K)` or extract audio (`MP3`, `M4A`, `Opus`, `WAV`, `FLAC`) with bitrate selection (`320 kbps` down to `96 kbps`, plus lossless).
- **Safe Video Upscaling:** Optional FFmpeg Lanczos upscaling for resolutions higher than the source, with a non-intrusive high-CPU notice.
- **Collision-Safe Saving:** Downloads to temporary files first and atomically renames outputs with incremental numbering (`video (1).mp4`, `video (2).mp4`) so existing files are never overwritten.
- **Browser Cookie Resilience:** Optional cookie integration for supported browsers with automatic fallback for public videos when browser cookie databases are locked.
- **Bilingual Interface & Themes:** Instant runtime switching between **English** and **Português (Brasil)**, as well as **Light** and **Dark** themes.
- **Built-in Updater:** Checks GitHub Releases and verifies installer integrity using SHA-256 checksums (`checksums.txt`) before launching.

> **Platform & Requirements:** Supported on **Windows 10 (22H2 or later)** and **Windows 11**, **64-bit (x64)** only. Android support is under early exploration and not yet available for release.

---

## Windows Installation (x64)

1. Download the latest installer (`VideoDownloader_Setup.exe`) and `checksums.txt` from the [GitHub Releases](https://github.com/hiskjuc/VideoDownloader-Updates/releases) page.
2. *(Optional)* Verify the installer's SHA-256 hash against `checksums.txt`.
3. Run `VideoDownloader_Setup.exe` (Administrator privileges required) and follow the setup wizard.
4. Launch **VANO** from the Start Menu or Desktop shortcut.

---

## Version History

See [CHANGELOG.md](CHANGELOG.md) for the full release history:

- **v1.4.0** — Complete frontend rebuild in Qt Quick (QML), official VANO Balanced Ribbon visual identity, Light/Dark themes, PT-BR/EN i18n, updated BtbN FFmpeg 9.0 shared runtime, and built-in Licenses & Update dialogs.
- **v1.3.0** — Quality & bitrate selection, dynamic format inspection, safe FFmpeg Lanczos upscaling, collision-safe file naming, and cookie lock resilience.
- **v1.2.1** — Critical download start fix and worker exception handling.
- **v1.2.0** — Visual redesign with Light/Dark themes and sidebar navigation.
- **v1.1.0** — Built-in GitHub auto-updater with SHA-256 verification.

---

## Tech Stack

- **[Python](https://www.python.org/)** — Core runtime.
- **[PySide6 / Qt Quick (QML)](https://doc.qt.io/qtforpython-6/)** — Native Qt 6 QML desktop interface & Qt Linguist i18n.
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** — Media extraction and download engine.
- **[FFmpeg](https://ffmpeg.org/)** — Audio/video muxing, conversion, and Lanczos scaling (BtbN `win64-gpl-shared 9.0`).
- **[curl_cffi](https://github.com/lexiforest/curl_cffi)** — Browser TLS/HTTP impersonation support.
- **[PyInstaller](https://pyinstaller.org/)** & **[Inno Setup](https://jrsoftware.org/isinfo.php)** — Windows ONEDIR packaging and x64 installer.

---

## Contributing & License

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for local setup, test execution, and translation instructions.

- **VANO Source Code License:** VANO's own source code is licensed under the **GNU General Public License v3.0 only (`GPL-3.0-only`)**. See the full license text in [LICENSE](LICENSE).
- **Redistribution & Modification:** Anyone may use, copy, modify, and redistribute VANO (for free or commercially) under the terms of `GPL-3.0-only`, provided that modified distributions preserve license notices and make the complete corresponding source code available under the same license.
- **Third-Party Components:** Bundled and linked third-party dependencies (including PySide6/Qt 6, yt-dlp, curl_cffi, and precompiled FFmpeg/FFprobe shared binaries from [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) `win64-gpl-shared 9.0`) retain their respective licenses. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSES/](LICENSES/), [LICENSE-FFMPEG.txt](LICENSE-FFMPEG.txt), and [third_party/ffmpeg/README.md](third_party/ffmpeg/README.md) for attributions and corresponding-source details.

VANO is an independent project and is not affiliated with yt-dlp.
