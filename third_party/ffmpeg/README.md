# FFmpeg & FFprobe — Corresponding Source & GPLv3 Compliance Notes

## 1. Binários atualmente empacotados (BtbN `win64-gpl-shared`)

- **Fornecedor / Pipeline:** [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)
- **Release fixa:** `autobuild-2026-11-27-12-42` (`2026-11-27T12:43:26Z`)
- **Commit SHA (`BtbN/FFmpeg-Builds`):** `d05871a37b5fc80e00714c708edec35c7b9ebfb0`
- **Asset ZIP oficial:** `ffmpeg-n9.0.2-982-g836df4e858-win64-gpl-shared-9.0.zip`
- **SHA-256 do ZIP:** `94687d75c4d653c99cc071022f11b3990f0eb50aff185d1f5983b02eb2947af9`
- **Versão reportada:** `n9.0.2-982-g836df4e858-20261127` (commit FFmpeg `836df4e858`)
- **Compilador:** `gcc 16.2.0 (crosstool-NG 1.29.0.36_fbb6372)` (`x86_64-w64-mingw32`, UCRT)
- **Licença efetiva:** GNU General Public License v3 (`--enable-gpl --enable-version3`)
- **Compatibilidade Windows documentada:** Windows 10 22H2+ / Windows 11 x64.
- **Configuração completa (`-buildconf`):** registrada em [`buildconf-n9.0.2-btbn-shared.txt`](buildconf-n9.0.2-btbn-shared.txt).

### Inventário e SHA-256 dos 9 arquivos empacotados

| Arquivo | Tamanho | SHA-256 |
| :--- | :--- | :--- |
| `ffmpeg.exe` | `553.984` B | `1f246e6e131f0d5b3f36c30daf43e0a85a4dbc11a9ddc543e5c302bbcfc691b5` |
| `ffprobe.exe` | `272.384` B | `609d37d879483f6e573322a5509d6336ea6c02feb8b3345c71b51330c82664a7` |
| `avcodec-63.dll` | `122.043.904` B | `3fa3ad80d2d3eda70229366f2411f1db724c89a868a71b6728b233307b2ccc0f` |
| `avdevice-63.dll` | `4.950.528` B | `b5fb79814e0deb518865e7c931b5784496bca02913733ad74f38eecb5a5e5588` |
| `avfilter-12.dll` | `37.907.968` B | `61c3b94382c848a099a38d231d52f3ac0195adc44c815263c0eb6d4bf0fe5c55` |
| `avformat-63.dll` | `20.236.800` B | `f0d51cf5305f5300c233a17b8d510c2e84fa8178ac1b3e82d5310ef61b2ec089` |
| `avutil-61.dll` | `3.029.504` B | `f2658dc72258cd7edf03a761315772eac1bf56320e8e104e3d439542951daeed` |
| `swresample-7.dll` | `749.568` B | `c06661c314d7e7fe65ee66d53f499a8db2e930705ca92a2a05fac8d518f50c08` |
| `swscale-10.dll` | `2.364.928` B | `9bbf608b6be10ed0402dc4c76ef255a42b0db61fd38c295b046f14ea27f74fdc` |

## 2. Reprodução do build e Corresponding Source (GPLv3 Seção 6)

- **Receita exata de compilação:** `https://github.com/BtbN/FFmpeg-Builds/tree/d05871a37b5fc80e00714c708edec35c7b9ebfb0` (`scripts.d/`, Dockerfiles e `variants/win64-gpl-shared.sh`).
- **Código-fonte do FFmpeg:** `https://github.com/FFmpeg/FFmpeg/commit/836df4e858` (branch `release/9.0`).
- **Disponibilização em releases públicas:** o pacote local de fontes (`vano-1.4.0-ffmpeg-btbn-recipe-and-core-source.zip`, `1.360.441.937` B, SHA-256 `419a7229bb72f68fc2b8b564cbbfd958febb306d84d630d639298d7a7ba5a0c9`) e seu manifesto interno (`manifest.json`) reúnem a receita completa do BtbN (`d05871a37b`), o código-fonte do FFmpeg (`836df4e858`), todas as **96** dependências externas únicas ativas da variante `win64-gpl-shared` (addin `9.0`), **14** submódulos/subprojects/`DEPS` necessários e o vendor offline completo das dependências Rust (`273` crates de `rav1e` + `352` crates de `librsvg`, com `.cargo-checksum.json`, `Cargo.lock` originais preservados e manifestos individuais verificados por SHA-256).
- **Escopo e limitações da validação do Corresponding Source:**
  - Os `625` crates Rust (`rav1e` e `librsvg`) foram validados offline com Cargo `1.100.1` via `cargo metadata --locked --offline` e `cargo vendor --locked --offline --versioned-dirs --respect-source-config`, resultando em `33.284` arquivos comuns com zero divergências de conteúdo ou checksum.
  - A compilação cruzada completa para o alvo Windows GNU (`x86_64-w64-mingw32`) **não foi executada** no ambiente de preparação por ausência de toolchain MinGW-w64 e ambiente Docker ativo no host.
  - Como o script upstream `scripts.d/50-rav1e.sh` executa `cargo update cc` durante o CI do BtbN, existe incerteza documentada quanto à versão exata da crate `cc` resolvida naquele build remoto frente à versão `cc 1.2.26` preservada no `Cargo.lock` original de `rav1e`.

## 3. Referências oficiais

- [FFmpeg Legal & Licensing](https://ffmpeg.org/legal.html)
- [LICENSE-FFMPEG.txt](../../LICENSE-FFMPEG.txt)
