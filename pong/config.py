"""Preferencias: janela, som, cores e modelos comprados.

Arquivo separado do savegame.json de proposito: assim funciona mesmo
antes da persistencia do jogo estar aplicada.
"""

import json
import os
import sys

CONFIG_NAME = "config.json"
CONFIG_VERSION = 1

DEFAULTS = {
    "version": CONFIG_VERSION,
    "resolution": [0, 0],          # 0,0 = primeiro preset disponivel
    "fullscreen": False,
    "volume": 0.7,
    "paddle_color": "classic",
    "paddle_model": "classic",
    "owned_models": ["classic"],
}


def config_path():
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, CONFIG_NAME)


def sanitize(dados):
    """Nunca confia no arquivo: corrige tipo, faixa e valores absurdos."""
    limpo = dict(DEFAULTS)

    try:
        volume = float(dados.get("volume", DEFAULTS["volume"]))
    except (TypeError, ValueError):
        volume = DEFAULTS["volume"]
    limpo["volume"] = max(0.0, min(1.0, volume))

    resolucao = dados.get("resolution", DEFAULTS["resolution"])
    if (
        isinstance(resolucao, (list, tuple))
        and len(resolucao) == 2
        and all(isinstance(v, int) and v > 0 for v in resolucao)
    ):
        limpo["resolution"] = [int(resolucao[0]), int(resolucao[1])]
    else:
        limpo["resolution"] = list(DEFAULTS["resolution"])

    limpo["fullscreen"] = bool(dados.get("fullscreen", False))

    for chave in ("paddle_color", "paddle_model"):
        valor = dados.get(chave, DEFAULTS[chave])
        limpo[chave] = valor if isinstance(valor, str) and valor else DEFAULTS[chave]

    modelos = dados.get("owned_models", DEFAULTS["owned_models"])
    if isinstance(modelos, (list, tuple)):
        limpo["owned_models"] = [
            str(m) for m in modelos if isinstance(m, str)
        ] or ["classic"]
    else:
        limpo["owned_models"] = ["classic"]

    limpo["version"] = CONFIG_VERSION
    return limpo


def load_config():
    dados = dict(DEFAULTS)
    caminho = config_path()
    if os.path.isfile(caminho):
        try:
            with open(caminho, encoding="utf-8") as arquivo:
                lido = json.load(arquivo)
            if isinstance(lido, dict) and lido.get("version") == CONFIG_VERSION:
                dados.update({k: v for k, v in lido.items() if k in DEFAULTS})
        except (OSError, ValueError):
            pass
    return sanitize(dados)


def save_config(dados):
    caminho = config_path()
    temporario = caminho + ".tmp"
    try:
        with open(temporario, "w", encoding="utf-8") as arquivo:
            json.dump(sanitize(dados), arquivo, indent=2)
        os.replace(temporario, caminho)
        return True
    except OSError:
        return False


def delete_config():
    try:
        os.remove(config_path())
        return True
    except OSError:
        return False