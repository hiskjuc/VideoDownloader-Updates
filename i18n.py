"""
Módulo de internacionalização (i18n) do VANO para Windows (Qt Linguist / QTranslator).
Gerencia detecção de idioma do sistema, carregamento de arquivos .qm,
resolução de diretório empacotado (PyInstaller) e tradução de mensagens do núcleo.
"""

import os
import re
import sys
import pathlib
from PySide6.QtCore import QCoreApplication, QLocale, QTranslator

SUPPORTED_LANGUAGES = ("system", "pt_BR", "en")


def get_translations_dir() -> pathlib.Path:
    """Retorna o diretório contendo os arquivos .qm compilados (dev ou PyInstaller)."""
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            cand = pathlib.Path(meipass) / "translations"
            if cand.exists():
                return cand
        return pathlib.Path(os.path.dirname(sys.executable)) / "translations"
    return pathlib.Path(__file__).resolve().parent / "translations"


def resolve_language(preference: str, system_locale_name: str = None) -> str:
    """
    Resolve a preferência salva ('system', 'pt_BR', 'en') para o código de idioma ativo ('pt_BR' ou 'en').
    """
    pref = (preference or "system").strip()
    if pref in ("pt_BR", "en"):
        return pref

    loc_name = system_locale_name if system_locale_name is not None else QLocale.system().name()
    if (loc_name or "").lower().startswith("pt"):
        return "pt_BR"
    return "en"


def install_translator(app: QCoreApplication, lang_code: str) -> QTranslator | None:
    """
    Remove qualquer tradutor VANO anterior e instala o QTranslator correspondente a `lang_code`.
    """
    if app is None:
        return None

    old_translator = getattr(app, "_vano_translator", None)
    if old_translator is not None:
        app.removeTranslator(old_translator)
        app._vano_translator = None

    resolved = resolve_language(lang_code)
    qm_path = get_translations_dir() / f"vano_{resolved}.qm"
    if not qm_path.exists():
        return None

    translator = QTranslator(app)
    if translator.load(str(qm_path)):
        app.installTranslator(translator)
        app._vano_translator = translator
        return translator
    return None


def translate_resolution_label(key: str, default_label: str) -> str:
    """Traduz rótulos de resolução mantendo a chave interna estável."""
    if key == "best":
        return QCoreApplication.translate("VanoFormats", "Melhor disponível (padrão)")
    return default_label


def translate_bitrate_label(key: str, default_label: str) -> str:
    """Traduz rótulos de taxa de bits de áudio mantendo a chave interna estável."""
    mapping = {
        "best": QCoreApplication.translate("VanoFormats", "Melhor disponível (padrão)"),
        "320k": QCoreApplication.translate("VanoFormats", "320 kbps (Alta fidelidade)"),
        "192k": QCoreApplication.translate("VanoFormats", "192 kbps (Padrão)"),
    }
    return mapping.get(key, default_label)


def translate_core_message(msg: str) -> str:
    """
    Traduz mensagens de status/erro emitidas pelo núcleo (downloader/updater)
    sem acoplar downloader.py ou updater.py à camada de interface Qt.
    """
    if not msg:
        return msg

    exact_map = {
        "Sem permissão para salvar na pasta de destino.": QCoreApplication.translate("CoreMessages", "Sem permissão para salvar na pasta de destino."),
        "O caminho de destino é inválido ou inacessível.": QCoreApplication.translate("CoreMessages", "O caminho de destino é inválido ou inacessível."),
        "A página não contém uma mídia compatível.": QCoreApplication.translate("CoreMessages", "A página não contém uma mídia compatível."),
        "A página não contém informações de mídia compatíveis.": QCoreApplication.translate("CoreMessages", "A página não contém informações de mídia compatíveis."),
        "Download cancelado pelo usuário.": QCoreApplication.translate("CoreMessages", "Download cancelado pelo usuário."),
        "Formato solicitado indisponível ou a página não contém mídia compatível.": QCoreApplication.translate("CoreMessages", "Formato solicitado indisponível ou a página não contém mídia compatível."),
        "O conteúdo possui uma proteção (DRM) que impede o download.": QCoreApplication.translate("CoreMessages", "O conteúdo possui uma proteção (DRM) que impede o download."),
        "O vídeo requer autenticação para ser acessado.": QCoreApplication.translate("CoreMessages", "O vídeo requer autenticação para ser acessado."),
        "O site não é suportado ou a URL é inválida.": QCoreApplication.translate("CoreMessages", "O site não é suportado ou a URL é inválida."),
        "O vídeo não está disponível ou foi excluído.": QCoreApplication.translate("CoreMessages", "O vídeo não está disponível ou foi excluído."),
        "Este vídeo é privado.": QCoreApplication.translate("CoreMessages", "Este vídeo é privado."),
        "Erro de rede. Verifique sua conexão.": QCoreApplication.translate("CoreMessages", "Erro de rede. Verifique sua conexão."),
        "O download falhou. Verifique a URL e tente novamente.": QCoreApplication.translate("CoreMessages", "O download falhou. Verifique a URL e tente novamente."),
        "Ocorreu um erro inesperado. Verifique o console.": QCoreApplication.translate("CoreMessages", "Ocorreu um erro inesperado. Verifique o console."),
        "Processando mídia...": QCoreApplication.translate("CoreMessages", "Processando mídia..."),
        "Repositório de atualizações não configurado.": QCoreApplication.translate("CoreMessages", "Repositório de atualizações não configurado."),
        "Resposta inválida da API de atualizações.": QCoreApplication.translate("CoreMessages", "Resposta inválida da API de atualizações."),
        "Lista de arquivos da release é inválida.": QCoreApplication.translate("CoreMessages", "Lista de arquivos da release é inválida."),
        "A URL do instalador na release não pertence à origem oficial esperada.": QCoreApplication.translate("CoreMessages", "A URL do instalador na release não pertence à origem oficial esperada."),
        "A release não fornece digest SHA-256 nem manifesto checksums.txt confiável.": QCoreApplication.translate("CoreMessages", "A release não fornece digest SHA-256 nem manifesto checksums.txt confiável."),
        "Erro ao obter dados da mídia": QCoreApplication.translate("CoreMessages", "Erro ao obter dados da mídia"),
    }
    if msg in exact_map:
        return exact_map[msg]

    m = re.match(r"^Extraindo e convertendo áudio para ([A-Z0-9]+)\.\.\.$", msg)
    if m:
        return QCoreApplication.translate("CoreMessages", "Extraindo e convertendo áudio para {fmt}...").format(fmt=m.group(1))

    m = re.match(r"^Processando e convertendo vídeo para ([A-Z0-9]+)\.\.\.$", msg)
    if m:
        return QCoreApplication.translate("CoreMessages", "Processando e convertendo vídeo para {fmt}...").format(fmt=m.group(1))

    m = re.match(r"^Convertendo áudio para ([A-Z0-9]+) \(FFmpeg\)\.\.\.$", msg)
    if m:
        return QCoreApplication.translate("CoreMessages", "Convertendo áudio para {fmt} (FFmpeg)...").format(fmt=m.group(1))

    m = re.match(r"^Finalizando contêiner ([A-Z0-9]+) \(FFmpeg\)\.\.\.$", msg)
    if m:
        return QCoreApplication.translate("CoreMessages", "Finalizando contêiner {fmt} (FFmpeg)...").format(fmt=m.group(1))

    m = re.match(r"^Melhorando resolução para ([^\s]+) \(Upscaling FFmpeg Lanczos\)\.\.\.$", msg)
    if m:
        return QCoreApplication.translate("CoreMessages", "Melhorando resolução para {res} (Upscaling FFmpeg Lanczos)...").format(res=m.group(1))

    m = re.match(r"^A resolução ([^\s]+) não está disponível para este vídeo \(máxima disponível: (\d+)p\)\.$", msg)
    if m:
        return QCoreApplication.translate(
            "CoreMessages",
            "A resolução {req} não está disponível para este vídeo (máxima disponível: {max_h}p)."
        ).format(req=m.group(1), max_h=m.group(2))

    return msg
