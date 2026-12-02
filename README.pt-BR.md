<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/png/vano-logo-dark-hires.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/png/vano-logo-horizontal-hires.png">
    <img src="assets/brand/png/vano-logo-horizontal-hires.png" alt="VANO" width="320">
  </picture>
</p>

<p align="center">
  <img src="assets/brand/png/scales-symbol/vano-symbol-32px.png" alt="Símbolo VANO Balanced Ribbon" width="24" height="24" align="absmiddle">
  &nbsp;<strong>Baixe seus vídeos e áudios favoritos com simplicidade.</strong>
  <br>
  Aplicativo desktop moderno para Windows x64 desenvolvido com Python, PySide6 (Qt Quick / QML), yt-dlp e FFmpeg.
</p>

<p align="center">
  <a href="README.md">English</a>
  ·
  <a href="CHANGELOG.md">Changelog</a>
  ·
  <a href="https://github.com/hiskjuc/VideoDownloader-Updates/releases">Releases</a>
</p>

<p align="center">
  <a href="https://github.com/hiskjuc/VideoDownloader-Updates/releases/latest/download/VideoDownloader_Setup.exe">
    <img src="https://img.shields.io/badge/Windows-Baixar%20Instalador-7C3AED?style=for-the-badge&logo=windows&logoColor=white" alt="Baixar para Windows">
  </a>
</p>

---

## Capturas de Tela

| Modo Claro (Light Mode) | Modo Escuro (Dark Mode) |
| :---: | :---: |
| ![VANO Modo Claro](docs/screenshots/qml-final/home-empty-light-pt-br.png) | ![VANO Modo Escuro](docs/screenshots/qml-final/home-empty-dark-pt-br.png) |

| Configurações (PT-BR) | Sobre e Licenças |
| :---: | :---: |
| ![VANO Configurações](docs/screenshots/qml-final/settings-light-pt-br.png) | ![VANO Sobre](docs/screenshots/qml-final/info-light.png) |

---

## Funcionalidades (Windows x64)

- **Análise Inteligente de Links:** Inspeciona URLs coladas e exibe um cartão discreto com título original, plataforma e duração, além das resoluções realmente disponíveis.
- **Modos Vídeo e Somente Áudio:** Baixe vídeos (`MP4`, `MKV`, `WebM`, `MOV`, `AVI`) até `2160p (4K)` ou extraia áudios (`MP3`, `M4A`, `Opus`, `WAV`, `FLAC`) com escolha de taxa de bits (`320 kbps` até `96 kbps`, além de lossless).
- **Upscaling Seguro com FFmpeg:** Redimensionamento opcional via filtro Lanczos para resoluções acima da original, com aviso discreto de alto consumo de CPU.
- **Proteção contra Sobrescrita:** Baixa em arquivo temporário isolado e publica o arquivo final atomicamente com numeração incremental (`video (1).mp4`, `video (2).mp4`) sem sobrescrever downloads anteriores.
- **Resiliência com Cookies:** Leitura opcional de cookies de navegadores compatíveis com fallback automático sem cookies para mídias públicas caso o banco do navegador esteja bloqueado.
- **Interface Bilíngue e Temas:** Troca instantânea em tempo real entre **Português (Brasil)** e **Inglês**, além de **Modo Claro** e **Modo Escuro**.
- **Atualizador Integrado:** Verifica novas versões nas GitHub Releases e valida a integridade SHA-256 (`checksums.txt`) antes de executar o instalador.

> **Plataforma e Requisitos:** Suportado em **Windows 10 (22H2 ou superior)** e **Windows 11**, somente **64 bits (x64)**. O suporte para Android está em fase inicial de exploração e ainda não está disponível para uso público.

---

## Instalação no Windows (x64)

1. Baixe o instalador mais recente (`VideoDownloader_Setup.exe`) e o arquivo `checksums.txt` na página de [GitHub Releases](https://github.com/hiskjuc/VideoDownloader-Updates/releases).
2. *(Opcional)* Verifique o hash SHA-256 do instalador usando `checksums.txt`.
3. Execute `VideoDownloader_Setup.exe` (privilégios de administrador necessários) e siga o assistente de instalação.
4. Abra o **VANO** pelo Menu Iniciar ou pelo atalho na Área de Trabalho.

---

## Histórico de Versões

Consulte [CHANGELOG.md](CHANGELOG.md) para o histórico completo:

- **v1.4.0** — Reconstrução completa do frontend em Qt Quick (QML), identidade visual oficial VANO Balanced Ribbon, temas Claro/Escuro, i18n PT-BR/EN, atualização do runtime compartilhado FFmpeg 9.0 (BtbN) e diálogos integrados de Licenças e Atualização.
- **v1.3.0** — Seleção de qualidade e bitrate, inspeção dinâmica de formatos, upscaling seguro FFmpeg Lanczos, proteção contra sobrescrita e fallback resiliente de cookies.
- **v1.2.1** — Correção crítica no início de downloads e proteção contra exceções no worker.
- **v1.2.0** — Redesign visual com Light/Dark Mode e navegação lateral.
- **v1.1.0** — Atualizador automático integrado com verificação SHA-256.

---

## Tecnologias Utilizadas

- **[Python](https://www.python.org/)** — Linguagem principal.
- **[PySide6 / Qt Quick (QML)](https://doc.qt.io/qtforpython-6/)** — Interface gráfica nativa Qt 6 QML e internacionalização via Qt Linguist.
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** — Motor de extração e download de mídias.
- **[FFmpeg](https://ffmpeg.org/)** — Mesclagem, conversão e upscaling Lanczos (BtbN `win64-gpl-shared 9.0`).
- **[curl_cffi](https://github.com/lexiforest/curl_cffi)** — Suporte a impersonação HTTP/TLS.
- **[PyInstaller](https://pyinstaller.org/)** e **[Inno Setup](https://jrsoftware.org/isinfo.php)** — Empacotamento ONEDIR e instalador Windows x64.

---

## Contribuição e Licença

Contribuições são bem-vindas! Leia [CONTRIBUTING.md](CONTRIBUTING.md) para instruções de ambiente local, execução de testes e traduções.

- **Licença do Código Próprio do VANO:** O código-fonte próprio do VANO é licenciado sob a **GNU General Public License v3.0 only (`GPL-3.0-only`)**. O texto integral encontra-se em [LICENSE](LICENSE).
- **Redistribuição e Modificação:** Qualquer pessoa pode usar, copiar, modificar e redistribuir o VANO (gratuitamente ou comercialmente) nos termos da `GPL-3.0-only`, desde que mantenha os avisos de licença e disponibilize o código-fonte correspondente completo sob a mesma licença em versões distribuídas.
- **Componentes de Terceiros:** As dependências e binários empacotados (como PySide6/Qt 6, yt-dlp, curl_cffi e binários compartilhados pré-compilados FFmpeg/FFprobe do [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) `win64-gpl-shared 9.0`) mantêm suas respectivas licenças. Consulte [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSES/](LICENSES/), [LICENSE-FFMPEG.txt](LICENSE-FFMPEG.txt) e [third_party/ffmpeg/README.md](third_party/ffmpeg/README.md) para atribuições e detalhes sobre fontes correspondentes.

O VANO é um projeto independente e não é afiliado ao yt-dlp.
