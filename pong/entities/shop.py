"""Loja: moedas, melhorias com juros, modelos de raquete e desenho da moeda."""

from enum import Enum

import pygame

from settings import Settings


class ShopItem(Enum):
    PADDLE_SIZE = "paddle_size"
    MAGNET = "magnet"
    BALL_SIZE = "ball_size"
    BALL_SPEED = "ball_speed"


INFO = {
    ShopItem.PADDLE_SIZE: {
        "titulo": "RAQUETE MAIOR",
        "texto": "+5% de altura por compra",
        "passo": lambda: Settings.SHOP_PADDLE_SIZE_STEP,
        "max": lambda: Settings.SHOP_PADDLE_SIZE_MAX,
        "rotulo": lambda v: f"+{v * 100:.0f}%",
    },
    ShopItem.MAGNET: {
        "titulo": "IMA",
        "texto": "puxa a bola para o centro da raquete",
        "passo": lambda: Settings.SHOP_MAGNET_STEP,
        "max": lambda: Settings.SHOP_MAGNET_MAX,
        "rotulo": lambda v: f"{v:.1f}".replace(".", ","),
    },
    ShopItem.BALL_SIZE: {
        "titulo": "BOLA MAIOR",
        "texto": "+5% de tamanho por compra",
        "passo": lambda: Settings.SHOP_BALL_SIZE_STEP,
        "max": lambda: Settings.SHOP_BALL_SIZE_MAX,
        "rotulo": lambda v: f"+{v * 100:.0f}%",
    },
    ShopItem.BALL_SPEED: {
        "titulo": "SAÍDA RÁPIDA",
        "texto": "+5% de velocidade ao rebater",
        "passo": lambda: Settings.SHOP_BALL_SPEED_STEP,
        "max": lambda: Settings.SHOP_BALL_SPEED_MAX,
        "rotulo": lambda v: f"+{v * 100:.0f}%",
    },
}


def teto_texto(item):
    """O teto do item ja formatado para a tela da loja."""
    valor = INFO[item]["max"]()
    if item == ShopItem.MAGNET:
        return f"max {valor:.1f} de atração".replace(".", ",")
    return f"max +{valor * 100:.0f}%"


class PaddleModel(Enum):
    CLASSIC = "classic"
    GREEN = "green"
    BLUE = "blue"
    RED = "red"
    GOLD = "gold"


# TODA entrada precisa de "preco". E dele que a loja le o valor do modelo.
MODEL_INFO = {
    PaddleModel.CLASSIC: {
        "nome": "CLASSICA",
        "cor": None,
        "preco": 0.0,
        "speed": 0.0,
        "height": 0.0,
        "magnet": 0.0,
        "texto": "sem bônus, usa a cor do menu",
    },
    PaddleModel.GREEN: {
        "nome": "VERDE",
        "cor": (120, 235, 140),
        "preco": 60.0,
        "speed": 0.10,
        "height": 0.0,
        "magnet": 0.4,
        "texto": "+10% de saida   +0,4 de ima",
    },
    PaddleModel.BLUE: {
        "nome": "AZUL",
        "cor": (110, 190, 255),
        "preco": 80.0,
        "speed": 0.0,
        "height": 0.14,
        "magnet": 0.2,
        "texto": "+14% de altura   +0,2 de ima",
    },
    PaddleModel.RED: {
        "nome": "VERMELHA",
        "cor": (255, 110, 110),
        "preco": 110.0,
        "speed": 0.18,
        "height": -0.06,
        "magnet": 0.0,
        "texto": "+18% de saida   -6% de altura",
    },
    PaddleModel.GOLD: {
        "nome": "DOURADA",
        "cor": (255, 205, 70),
        "preco": 150.0,
        "speed": 0.08,
        "height": 0.06,
        "magnet": 0.3,
        "texto": "+8% saida  +6% altura  +0,3 ima",
    },
}


def format_coins(valor):
    """1 -> '1'   1.5 -> '1,5'"""
    if abs(valor - round(valor)) < 0.001:
        return str(int(round(valor)))
    return f"{valor:.1f}".replace(".", ",")


def draw_coin(surface, center, raio=9, cor=None):
    cor = cor or Settings.COIN_COLOR
    pygame.draw.circle(surface, cor, center, raio)
    pygame.draw.circle(
        surface, Settings.COIN_EDGE, center, raio, width=2
    )
    pygame.draw.circle(
        surface, Settings.COIN_EDGE, center, max(2, raio - 4), width=1
    )


class Shop:
    """Moedas, melhorias e modelos de um lado. Vive no Game, sobrevive as fases."""

    def __init__(self, side, coins=0.0):
        self.side = side
        self.coins = float(coins)
        self.levels = {item: 0.0 for item in ShopItem}
        self.purchases = {item: 0 for item in ShopItem}
        self.models = {PaddleModel.CLASSIC}
        self.model = PaddleModel.CLASSIC

    # ---------- dinheiro ----------
    def add_coins(self, amount):
        if amount > 0:
            self.coins += amount

    def can_afford(self, amount):
        return self.coins + 1e-9 >= amount

    # ---------- melhorias ----------
    def price(self, item):
        """Preco calculado, nunca guardado: 20% de juros por compra."""
        return Settings.SHOP_BASE_PRICE * (
            Settings.SHOP_PRICE_GROWTH ** self.purchases[item]
        )

    def is_maxed(self, item):
        return self.levels[item] >= INFO[item]["max"]() - 1e-9

    def buy(self, item):
        if self.is_maxed(item):
            return "teto"

        preco = self.price(item)
        if not self.can_afford(preco):
            return "sem moedas"

        self.coins -= preco
        self.purchases[item] += 1
        self.levels[item] = min(
            INFO[item]["max"](),
            round(self.levels[item] + INFO[item]["passo"](), 6),
        )
        return "ok"

    def bonus(self, item):
        return self.levels[item]

    def label(self, item):
        return INFO[item]["rotulo"](self.levels[item])

    # ---------- modelos ----------
    def owns(self, model):
        return model in self.models

    def model_bonus(self, chave):
        return MODEL_INFO[self.model][chave]

    def model_price(self, model):
        """Leitor seguro do preco: nunca deixa a loja quebrar por chave faltando."""
        return float(MODEL_INFO[model].get("preco", 0.0))

    def buy_model(self, model):
        if self.owns(model):
            return "ja tem"

        preco = self.model_price(model)
        if not self.can_afford(preco):
            return "sem moedas"

        self.coins -= preco
        self.models.add(model)
        self.model = model
        return "ok"

    def equip(self, model):
        if model not in self.models:
            return False
        self.model = model
        return True

    def paddle_color(self, fallback):
        cor = MODEL_INFO[self.model]["cor"]
        return cor if cor is not None else tuple(fallback)

    # ---------- efeitos somados (melhoria comprada + modelo) ----------
    def height_scale(self):
        escala = (
            1.0 + self.levels[ShopItem.PADDLE_SIZE] + self.model_bonus("height")
        )
        minimo = getattr(Settings, "MODEL_HEIGHT_MIN", 0.6)
        teto = getattr(Settings, "MODEL_HEIGHT_SAFETY", 2.0)
        return max(minimo, min(teto, escala))

    def paddle_speed(self):
        return (
            1.0
            + self.levels[ShopItem.BALL_SPEED]
            + self.model_bonus("speed")
        )

    def magnet_total(self):
        total = self.levels[ShopItem.MAGNET] + self.model_bonus("magnet")
        teto = getattr(Settings, "MODEL_MAGNET_SAFETY", 3.0)
        return max(0.0, min(teto, total))

    # ---------- zerar ----------
    def reset(self):
        self.coins = 0.0
        self.levels = {item: 0.0 for item in ShopItem}
        self.purchases = {item: 0 for item in ShopItem}
        self.models = {PaddleModel.CLASSIC}
        self.model = PaddleModel.CLASSIC