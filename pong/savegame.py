"""Persistencia do progresso: moedas, melhorias e raquetes (savegame.json).

Separado do config.json de proposito:
  config.json   -> preferencias (resolucao, volume, cor da raquete)
  savegame.json -> progresso (moedas, melhorias, raquetes compradas)
"""

import json
import os
import sys

from entities.shop import INFO, ShopItem

try:  # modelos de raquete sao opcionais
    from entities.shop import PaddleModel
except ImportError:  # shop.py ainda sem modelos
    PaddleModel = None

SAVE_NAME = "savegame.json"
SAVE_VERSION = 2


def save_path():
    """Pasta do executavel quando empacotado, senao a pasta do projeto."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, SAVE_NAME)


def _cap(item):
    """Teto do item, aceitando lambda ou numero fixo no INFO."""
    valor = INFO[item]["max"]
    return float(valor() if callable(valor) else valor)


def _to_float(valor, padrao=0.0):
    try:
        return float(valor)
    except (TypeError, ValueError):
        return padrao


def _to_int(valor, padrao=0):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return padrao


def _shop_to_dict(shop):
    dados = {
        "coins": round(float(shop.coins), 2),
        "levels": {
            item.value: round(float(shop.levels[item]), 6) for item in ShopItem
        },
        "purchases": {
            item.value: int(shop.purchases[item]) for item in ShopItem
        },
    }

    if PaddleModel is not None and hasattr(shop, "models"):
        dados["models"] = sorted(modelo.value for modelo in shop.models)
        dados["model"] = shop.model.value

    return dados


def _shop_from_dict(shop, dados):
    """Restaura um lado. Nunca confia no que esta no arquivo."""
    shop.coins = max(0.0, _to_float(dados.get("coins", 0.0)))

    niveis = dados.get("levels", {}) or {}
    compras = dados.get("purchases", {}) or {}

    for item in ShopItem:
        nivel = _to_float(niveis.get(item.value, 0.0))
        shop.levels[item] = max(0.0, min(nivel, _cap(item)))
        shop.purchases[item] = max(0, _to_int(compras.get(item.value, 0)))

    if PaddleModel is None or not hasattr(shop, "models"):
        return

    donos = {PaddleModel.CLASSIC}
    modelos = dados.get("models", []) or []
    if isinstance(modelos, (list, tuple)):
        for nome in modelos:
            try:
                donos.add(PaddleModel(nome))
            except (ValueError, TypeError):
                continue
    shop.models = donos

    try:
        equipada = PaddleModel(dados.get("model", "classic"))
    except (ValueError, TypeError):
        equipada = PaddleModel.CLASSIC
    shop.model = equipada if equipada in donos else PaddleModel.CLASSIC


def save_game(shops):
    """Grava num temporario e substitui. Fechar no meio nao corrompe."""
    dados = {
        "version": SAVE_VERSION,
        "shops": {lado: _shop_to_dict(shop) for lado, shop in shops.items()},
    }

    caminho = save_path()
    temporario = caminho + ".tmp"
    try:
        with open(temporario, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, indent=2, ensure_ascii=False)
        os.replace(temporario, caminho)
        return True
    except OSError:
        return False


def load_game(shops):
    """Le o arquivo se existir e for valido. True quando carregou algo."""
    caminho = save_path()
    if not os.path.isfile(caminho):
        return False

    try:
        with open(caminho, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, ValueError):
        return False

    if not isinstance(dados, dict) or dados.get("version") != SAVE_VERSION:
        return False

    guardado = dados.get("shops", {}) or {}
    for lado, shop in shops.items():
        _shop_from_dict(shop, guardado.get(lado, {}) or {})
    return True


def delete_save():
    try:
        os.remove(save_path())
        return True
    except OSError:
        return False


def has_save():
    return os.path.isfile(save_path())