# Third-Party Notices & License Compliance

O código-fonte próprio do **VANO** é distribuído sob a licença **GNU General Public License v3.0 only (`GPL-3.0-only`)**, cujo texto integral encontra-se no arquivo [`LICENSE`](LICENSE).

As dependências e componentes binários de terceiros abaixo mantêm suas respectivas licenças originais. Os textos completos das licenças encontram-se no diretório [`LICENSES/`](LICENSES/) e em [`LICENSE-FFMPEG.txt`](LICENSE-FFMPEG.txt).

---

## 1. Inventário de Componentes Empacotados (Runtime / `dist/`)

| Componente | Versão | Licença | Origem | Forma de distribuição | Obrigações |
|---|---|---|---|---|---|
| **Python (CPython)** | `3.14.3` | `PSF-2.0` | [python.org](https://www.python.org/) | Incorporado (`python314.dll`, `base_library.zip`) | Manter aviso de copyright e texto [`Python-PSF-2.0.txt`](LICENSES/Python-PSF-2.0.txt). Compatível com GPL-3.0-only. |
| **PySide6** | `6.12.0` | `LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only` | [Qt for Python](https://doc.qt.io/qtforpython-6/) | Vinculado dinamicamente em modo ONEDIR (`_internal/PySide6/*.pyd`, `pyside6.abi3.dll`, `pyside6qml.abi3.dll`) | Informar uso de Qt/PySide6, incluir [`LGPL-3.0-only.txt`](LICENSES/LGPL-3.0-only.txt), [`LICENSE`](LICENSE) (GPLv3) e [`PySide6-LicenseRef-Qt-Commercial.txt`](LICENSES/PySide6-LicenseRef-Qt-Commercial.txt); preservar possibilidade de substituição das bibliotecas dinâmicas. |
| **shiboken6** | `6.12.0` | `LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only` | [Qt for Python](https://doc.qt.io/qtforpython-6/) | Vinculado dinamicamente (`_internal/shiboken6/Shiboken.pyd`, `shiboken6.abi3.dll`) | Mesmas obrigações de PySide6; texto em [`shiboken6-LicenseRef-Qt-Commercial.txt`](LICENSES/shiboken6-LicenseRef-Qt-Commercial.txt). |
| **Qt 6 (DLLs e Plugins)** | `6.12.0` | `LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only` | [The Qt Company](https://doc.qt.io/qt-6/licensing.html) | Bibliotecas dinâmicas em `_internal/PySide6/` (`Qt6Core`, `Qt6Gui`, `Qt6Widgets`, `Qt6Svg`, `Qt6Network`, `Qt6OpenGL`, `Qt6Qml*`, `Qt6Quick*`, `Qt6QuickControls2*`, `Qt6QuickLayouts`, `Qt6QuickTemplates2`, além de módulos coletados pelo hook QML do PyInstaller) e `plugins/` | Incluir texto da LGPLv3/GPLv3 e permitir substituição/relink pelo usuário final (ver Seção 4). Compatível com GPL-3.0-only. |
| **yt-dlp** | `2026.8.19` | `Unlicense` | [github.com/yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) | Incorporado em `PYZ` (Python) | Domínio público; aviso preservado em [`yt-dlp-Unlicense.txt`](LICENSES/yt-dlp-Unlicense.txt). Compatível com GPL-3.0-only. |
| **curl_cffi** | `0.16.3` | `MIT` | [github.com/lexiforest/curl_cffi](https://github.com/lexiforest/curl_cffi) | Incorporado (`curl_cffi/`, `libcurl-impersonate-*.dll`) | Manter aviso de copyright e texto [`curl_cffi-MIT.txt`](LICENSES/curl_cffi-MIT.txt). Compatível com GPL-3.0-only. |
| **cffi** | `2.1.1` | `MIT-0` *(metadado)* / `MIT` *(arquivo `LICENSE`)* | [cffi.readthedocs.io](https://cffi.readthedocs.io/) | Incorporado (`_cffi_backend.cp314-win_amd64.pyd`) | Preservar [`cffi-MIT-0.txt`](LICENSES/cffi-MIT-0.txt). Compatível com GPL-3.0-only. |
| **pycparser** | `3.11` | `BSD-3-Clause` | [github.com/eliben/pycparser](https://github.com/eliben/pycparser) | Incorporado em `PYZ` | Manter aviso de copyright e [`pycparser-BSD-3-Clause.txt`](LICENSES/pycparser-BSD-3-Clause.txt). Compatível com GPL-3.0-only. |
| **requests** | `2.34.2` | `Apache-2.0` | [requests.readthedocs.io](https://requests.readthedocs.io/) | Incorporado em `PYZ` | Manter aviso e [`requests-Apache-2.0.txt`](LICENSES/requests-Apache-2.0.txt). Compatível com GPL-3.0-only. |
| **urllib3** | `2.8.0` | `MIT` | [urllib3.readthedocs.io](https://urllib3.readthedocs.io/) | Incorporado em `PYZ` | Manter aviso e [`urllib3-MIT.txt`](LICENSES/urllib3-MIT.txt). Compatível com GPL-3.0-only. |
| **certifi** | `2026.10.18` | `MPL-2.0` | [github.com/certifi/python-certifi](https://github.com/certifi/python-certifi) | Incorporado (`_internal/certifi/cacert.pem`) | Manter [`certifi-MPL-2.0.txt`](LICENSES/certifi-MPL-2.0.txt). MPL-2.0 é compatível com GPL-3.0-only (GPLv3 como licença secundária). |
| **charset-normalizer** | `3.5.2` | `MIT` | [github.com/jawah/charset_normalizer](https://github.com/jawah/charset_normalizer) | Incorporado (`_internal/charset_normalizer/`) | Manter [`charset-normalizer-MIT.txt`](LICENSES/charset-normalizer-MIT.txt). Compatível com GPL-3.0-only. |
| **idna** | `3.20` | `BSD-3-Clause` | [github.com/kjd/idna](https://github.com/kjd/idna) | Incorporado em `PYZ` | Manter [`idna-BSD-3-Clause.md`](LICENSES/idna-BSD-3-Clause.md). Compatível com GPL-3.0-only. |
| **setuptools** | `84.2.0` | `MIT` | [github.com/pypa/setuptools](https://github.com/pypa/setuptools) | Incorporado (`_internal/setuptools/`, via hook runtime) | Manter [`setuptools-MIT.txt`](LICENSES/setuptools-MIT.txt). Compatível com GPL-3.0-only. |
| **FFmpeg** | `n9.0.2-982-g836df4e858-20261127` (BtbN `win64-gpl-shared`) | `GPL-3.0-or-later` | [ffmpeg.org](https://ffmpeg.org/) / [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) (`autobuild-2026-11-27-12-42`) | Executável externo (`_internal/ffmpeg.exe`) + 7 DLLs compartilhadas (`avcodec-63`, `avdevice-63`, `avfilter-12`, `avformat-63`, `avutil-61`, `swresample-7`, `swscale-10`), invocado via subprocesso CLI | Incluir [`LICENSE-FFMPEG.txt`](LICENSE-FFMPEG.txt), [`third_party/ffmpeg/README.md`](third_party/ffmpeg/README.md), [`buildconf-n9.0.2-btbn-shared.txt`](third_party/ffmpeg/buildconf-n9.0.2-btbn-shared.txt) e pacote de código-fonte correspondente (ver Seção 3). Compatível com GPL-3.0-only. |
| **FFprobe** | `n9.0.2-982-g836df4e858-20261127` (BtbN `win64-gpl-shared`) | `GPL-3.0-or-later` | [ffmpeg.org](https://ffmpeg.org/) / [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) (`autobuild-2026-11-27-12-42`) | Executável externo (`_internal/ffprobe.exe`) compartilhando as 7 DLLs `libav`/`libsw` | Mesmas obrigações do FFmpeg (ver Seção 3). Compatível com GPL-3.0-only. |
| **Ícones SVG próprios (`ui/icons.py`, `installer/icon.ico`)** | — | `GPL-3.0-only` | Código próprio do projeto (`hskjc`) | Incorporado no código Python e `.exe` | Cobertos pela licença principal do VANO (`LICENSE`). |

---

## 2. Ferramentas de Build e Empacotamento (Não redistribuídas como código do app)

| Ferramenta | Versão | Licença | Uso no projeto |
|---|---|---|---|
| **PyInstaller** | `6.22.3` | `GPL-2.0-or-later` com exceção especial de bootloader | Empacotamento ONEDIR (`VideoDownloader.spec`); a exceção especial permite distribuir executáveis gerados sem impor GPL ao código do usuário. |
| **pyinstaller-hooks-contrib** | `2026.8` | `GPL-2.0-or-later` / `Apache-2.0` (misto por hook) | Hooks de análise em tempo de build (não redistribuídos no `dist/`). |
| **altgraph** (`0.17.5`), **pefile** (`2024.8.26`), **packaging** (`26.3`), **pywin32-ctypes** (`0.2.3`) | Ver `.venv` | `MIT` / `Apache-2.0 OR BSD-2-Clause` / `BSD-3-Clause` | Auxiliares do PyInstaller em tempo de build. |
| **Inno Setup** | `7.1.0` | Licença Inno Setup (permissiva para uso comercial/não comercial) | Geração do instalador Windows (`installer/VideoDownloader.iss`). |

---

## 3. Auditoria Detalhada do FFmpeg e FFprobe

### 3.1. Dados verificados diretamente nos binários (`ffmpeg.exe`, `ffprobe.exe` e 7 DLLs)
- **Fornecedor / Release fixa:** [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) — release `autobuild-2026-11-27-12-42` (`commit d05871a37b5fc80e00714c708edec35c7b9ebfb0`).
- **Asset oficial:** `ffmpeg-n9.0.2-982-g836df4e858-win64-gpl-shared-9.0.zip` (SHA-256: `94687d75c4d653c99cc071022f11b3990f0eb50aff185d1f5983b02eb2947af9`).
- **Versão:** `n9.0.2-982-g836df4e858-20261127` (commit FFmpeg `836df4e858`), compilado com `gcc 16.2.0 (crosstool-NG 1.29.0.36_fbb6372)`.
- **Licença:** GNU General Public License v3 (ou posterior), decorrente das flags `--enable-gpl --enable-version3 --enable-shared --disable-static`.
- **Configuração completa (`-buildconf`) e hashes SHA-256 dos 9 arquivos:** registrados em [`third_party/ffmpeg/README.md`](third_party/ffmpeg/README.md) e [`third_party/ffmpeg/buildconf-n9.0.2-btbn-shared.txt`](third_party/ffmpeg/buildconf-n9.0.2-btbn-shared.txt).

### 3.2. Forma de integração e obrigações de Código-Fonte Correspondente (GPLv3 Seção 6)
- O VANO executa `ffmpeg.exe` e `ffprobe.exe` como **processos separados via CLI** (`subprocess` e `yt-dlp`), compartilhando as 7 DLLs `libav`/`libsw` no diretório `_internal/`.
- Para atender às obrigações da **GPLv3 Seção 6** na distribuição pública:
  1. Preservar [`LICENSE-FFMPEG.txt`](LICENSE-FFMPEG.txt), [`third_party/ffmpeg/README.md`](third_party/ffmpeg/README.md) e [`third_party/ffmpeg/buildconf-n9.0.2-btbn-shared.txt`](third_party/ffmpeg/buildconf-n9.0.2-btbn-shared.txt) dentro do pacote distribuído.
  2. Disponibilizar junto à GitHub Release o pacote de receita + fontes correspondentes (`vano-1.4.0-ffmpeg-btbn-recipe-and-core-source.zip`, `1.360.441.937` B, SHA-256 `419a7229bb72f68fc2b8b564cbbfd958febb306d84d630d639298d7a7ba5a0c9`, contendo o commit `d05871a37b5fc80e00714c708edec35c7b9ebfb0` do `BtbN/FFmpeg-Builds`, o commit `836df4e858` do FFmpeg, todas as `96` dependências externas únicas ativas de `win64-gpl-shared` + `9.0`, `14` submódulos/subprojects/`DEPS` necessários e `625` crates Rust vendored — `273` de `rav1e` + `352` de `librsvg` — validados estruturalmente com Cargo `1.100.1 --locked --offline --versioned-dirs --respect-source-config`) como asset independente da Release. Nota: a compilação cruzada ponta a ponta para Windows GNU não foi executada no host por ausência de MinGW-w64/Docker ativo, e permanece documentada a incerteza sobre a versão exata da crate `cc` resolvida por `cargo update cc` no CI original do BtbN frente à `cc 1.2.26` preservada no `Cargo.lock` do `rav1e`.
  3. Referência oficial: <https://ffmpeg.org/legal.html>.

---

## 4. Auditoria Detalhada do PySide6 / shiboken6 / Qt 6

### 4.1. Componentes efetivamente incluídos em `dist/VideoDownloader/_internal/`
- **Módulos importados pelo código-fonte do VANO:**
  - Frontend oficial Qt Quick (QML): `PySide6.QtQml`, `PySide6.QtQuick`, `PySide6.QtQuickControls2`, `PySide6.QtCore`, `PySide6.QtGui`, `PySide6.QtWidgets` (para `QApplication` / diálogos nativos).
  - Modo fallback `--legacy-ui` e suporte a ícones: `PySide6.QtWidgets`, `PySide6.QtSvg`.
- **Arquivos efetivamente empacotados em `_internal/PySide6/`:**
  - Bindings: `pyside6.abi3.dll`, `pyside6qml.abi3.dll`, `QtCore.pyd`, `QtGui.pyd`, `QtNetwork.pyd`, `QtOpenGL.pyd`, `QtQml.pyd`, `QtQuick.pyd`, `QtQuickControls2.pyd`, `QtSvg.pyd`, `QtWidgets.pyd`, além de `shiboken6/Shiboken.pyd` e `shiboken6.abi3.dll`.
  - Núcleo Qt 6 utilizado diretamente: `Qt6Core.dll`, `Qt6Gui.dll`, `Qt6Widgets.dll`, `Qt6Svg.dll`, `Qt6Network.dll`, `Qt6OpenGL.dll`, `Qt6Qml.dll`, `Qt6QmlCore.dll`, `Qt6QmlMeta.dll`, `Qt6QmlModels.dll`, `Qt6QmlWorkerScript.dll`, `Qt6Quick.dll`, `Qt6QuickControls2.dll`, `Qt6QuickControls2Basic.dll`, `Qt6QuickControls2BasicStyleImpl.dll`, `Qt6QuickControls2Impl.dll`, `Qt6QuickLayouts.dll`, `Qt6QuickTemplates2.dll`, `Qt6ShaderTools.dll`, `opengl32sw.dll` (além de DLLs auxiliares coletadas automaticamente pelo hook `PySide6.QtQml` do PyInstaller).
  - Plugins em `_internal/PySide6/plugins/`: `generic`, `iconengines`, `imageformats`, `networkinformation`, `platforminputcontexts`, `platforms`, `qmltooling`, `styles`, `tls`.

### 4.2. Análise de conformidade (LGPLv3 / GPL-3.0-only)
- Todos os módulos Qt incluídos estão disponíveis sob **`LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only`** (verificado nos metadados do `PySide6==6.12.0`).
- **Compatibilidade:** Totalmente compatível com o licenciamento `GPL-3.0-only` do VANO.
- **Requisitos se distribuído sob LGPLv3 (referências: <https://doc.qt.io/qt-6/licensing.html>, <https://doc.qt.io/qt-6/lgpl.html>):**
  1. Exibir aviso informando que o aplicativo utiliza Qt / PySide6 sob LGPLv3 (atendido via este documento, [`LICENSES/LGPL-3.0-only.txt`](LICENSES/LGPL-3.0-only.txt) e o diálogo integrado `LicensesDialog.qml`).
  2. Fornecer cópias da LGPLv3 e GPLv3 dentro do pacote distribuído (atendido por `VideoDownloader.spec`, que empacota `LICENSE`, `THIRD_PARTY_NOTICES.md`, `LICENSE-FFMPEG.txt` e `LICENSES/` no ONEDIR).
  3. Permitir que o usuário modifique/substitua as bibliotecas Qt: o modo **ONEDIR** mantém `Qt6*.dll` como bibliotecas dinâmicas substituíveis em `_internal/PySide6/`, o que favorece o atendimento técnico da LGPLv3 Seção 4(d)(1); a substituição exige compatibilidade binária com os `.pyd` de `PySide6` (`6.12.0`). Os módulos `Qt6Qml*`, `Qt6Quick*` e `Qt6QuickControls2*` são essenciais ao frontend oficial QML e não devem ser removidos.

---

## 5. Titularidade e Cabeçalho SPDX Recomendado

- **Histórico Git:** Todos os 11 commits originais do repositório (`18/10/2026` a `02/11/2026`) foram realizados pelo usuário Git `hskjc`, sem contribuições de terceiros registradas no histórico. A definição formal do nome civil/organização titular para avisos `Copyright` aguarda confirmação do autor.
- **Cabeçalho SPDX recomendado para os arquivos Python próprios do VANO:**
  ```python
  # SPDX-License-Identifier: GPL-3.0-only
  ```
