# -*- mode: python ; coding: utf-8 -*-
import os

block_cipher = None

# Resolve o caminho absoluto do diretório contendo o arquivo .spec
spec_dir = os.path.abspath(SPECPATH)

import glob

ff_binaries = []
ffmpeg_path = os.path.join(spec_dir, 'ffmpeg.exe')
ffprobe_path = os.path.join(spec_dir, 'ffprobe.exe')

# Só inclui no empacotamento se ambos os binários estiverem disponíveis no diretório do .spec
if os.path.exists(ffmpeg_path) and os.path.exists(ffprobe_path):
    ff_binaries.append((ffmpeg_path, '.'))
    ff_binaries.append((ffprobe_path, '.'))
    for dll_pattern in ('avcodec-*.dll', 'avdevice-*.dll', 'avfilter-*.dll', 'avformat-*.dll', 'avutil-*.dll', 'swresample-*.dll', 'swscale-*.dll'):
        for dll_path in sorted(glob.glob(os.path.join(spec_dir, dll_pattern))):
            ff_binaries.append((dll_path, '.'))

extra_datas = []
for root_doc in ('LICENSE', 'THIRD_PARTY_NOTICES.md', 'LICENSE-FFMPEG.txt'):
    doc_path = os.path.join(spec_dir, root_doc)
    if os.path.exists(doc_path):
        extra_datas.append((doc_path, '.'))

licenses_dir = os.path.join(spec_dir, 'LICENSES')
if os.path.isdir(licenses_dir):
    for fname in os.listdir(licenses_dir):
        fpath = os.path.join(licenses_dir, fname)
        if os.path.isfile(fpath):
            extra_datas.append((fpath, 'LICENSES'))

ffmpeg_notices_dir = os.path.join(spec_dir, 'third_party', 'ffmpeg')
for fname in ('README.md', 'buildconf-n9.0.2-btbn-shared.txt'):
    fpath = os.path.join(ffmpeg_notices_dir, fname)
    if os.path.isfile(fpath):
        extra_datas.append((fpath, os.path.join('third_party', 'ffmpeg')))

translations_dir = os.path.join(spec_dir, 'translations')
if os.path.isdir(translations_dir):
    for fname in os.listdir(translations_dir):
        if fname.endswith('.qm'):
            extra_datas.append((os.path.join(translations_dir, fname), 'translations'))

brand_ico = os.path.join(spec_dir, 'assets', 'brand', 'vano-app-icon.ico')
if os.path.isfile(brand_ico):
    extra_datas.append((brand_ico, os.path.join('assets', 'brand')))

brand_svg_dir = os.path.join(spec_dir, 'assets', 'brand', 'svg')
if os.path.isdir(brand_svg_dir):
    for fname in os.listdir(brand_svg_dir):
        if fname.endswith('.svg'):
            extra_datas.append((os.path.join(brand_svg_dir, fname), os.path.join('assets', 'brand', 'svg')))

for logo_png in ('vano-logo-horizontal-hires.png', 'vano-logo-dark-hires.png'):
    logo_path = os.path.join(spec_dir, 'assets', 'brand', 'png', logo_png)
    if os.path.isfile(logo_path):
        extra_datas.append((logo_path, os.path.join('assets', 'brand', 'png')))

ui_qml_dir = os.path.join(spec_dir, 'ui_qml')
if os.path.isdir(ui_qml_dir):
    extra_datas.append((ui_qml_dir, 'ui_qml'))

a = Analysis(
    [os.path.join(spec_dir, 'main.py')],
    pathex=[spec_dir],
    binaries=ff_binaries,
    datas=extra_datas,
    hiddenimports=[
        'PySide6.QtQml',
        'PySide6.QtQuick',
        'PySide6.QtQuickControls2',
        'yt_dlp',
        'yt_dlp.extractor',
        'yt_dlp.utils',
        'yt_dlp.networking.impersonate',
        'curl_cffi',
        'requests',
        'version',
        'updater',
        'i18n',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VideoDownloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(spec_dir, 'installer', 'icon.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VideoDownloader',
)