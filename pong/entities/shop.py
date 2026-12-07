"""Loja: moedas, precos com juros compostos e melhorias compradas."""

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
        "teto": "max +50%",
        "passo": lambda: Settings.SHOP_PADDLE_SIZE_STEP,
        "max": lambda: Settings.SHOP_PADDLE_SIZE_MAX,
        "rotulo": lambda v: f"+{v * 100:.0f}%",
    },
    ShopItem.MAGNET: {
        "titulo": "IMA",
        "texto": "puxa a bola para o centro da raquete",
        "teto": lambda: f"max {Settings.SHOP_MAGNET_MAX:.1f} de atracao".replace(
            ".", ","
        ),
        "passo": lambda: Settings.SHOP_MAGNET_STEP,
        "max": lambda: Settings.SHOP_MAGNET_MAX,
        "rotulo": lambda v: f"{v:.1f}".replace(".", ","),
    },
    ShopItem.BALL_SIZE: {
        "titulo": "BOLA MAIOR",
        "texto": "+5% de tamanho por compra",
        "teto": "max +100%",
        "passo": lambda: Settings.SHOP_BALL_SIZE_STEP,
        "max": lambda: Settings.SHOP_BALL_SIZE_MAX,
        "rotulo": lambda v: f"+{v * 100:.0f}%",
    },
    ShopItem.BALL_SPEED: {
        "titulo": "SAIDA RAPIDA",
        "texto": "+5% de velocidade ao rebater",
        "teto": "max +50%",
        "passo": lambda: Settings.SHOP_BALL_SPEED_STEP,
        "max": lambda: Settings.SHOP_BALL_SPEED_MAX,
        "rotulo": lambda v: f"+{v * 100:.0f}%",
    },
}


def format_coins(valor):
    """12.0 -> '12'    12.5 -> '12,5'    14.4 -> '14,4'"""
    if abs(valor - round(valor)) < 0.001:
        return str(int(round(valor)))
    return f"{valor:.1f}".replace(".", ",")


def draw_coin(surface, center, raio=9, cor=None):
    cor = cor or Settings.COIN_COLOR
    pygame.draw.circle(surface, cor, center, raio)
    pygame.draw.circle(surface, Settings.COIN_EDGE, center, raio, width=2)
    pygame.draw.circle(surface, Settings.COIN_EDGE, center, max(2, raio - 4), width=1)


class Shop:
    """Moedas e melhorias de um lado. Vive no Game, entao persiste entre fases."""

    def __init__(self, side, coins=0.0):
        self.side = side
        self.coins = float(coins)
        self.levels = {item: 0.0 for item in ShopItem}
        self.purchases = {item: 0 for item in ShopItem}

    # ---------- dinheiro ----------
    def add_coins(self, amount):
        if amount > 0:
            self.coins += amount

    def can_afford(self, amount):
        return self.coins + 1e-9 >= amount

    # ---------- precos ----------
    def price(self, item):
        """Preco atual do item, com juros compostos por compra."""
        return Settings.SHOP_BASE_PRICE * (
            Settings.SHOP_PRICE_GROWTH ** self.purchases[item]
        )

    def is_maxed(self, item):
        return self.levels[item] >= INFO[item]["max"]() - 1e-9

    # ---------- compra ----------
    def buy(self, item):
        """Devolve 'ok', 'teto' ou 'sem moedas'."""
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

    # ---------- efeitos ----------
    def bonus(self, item):
        return self.levels[item]

    def label(self, item):
        return INFO[item]["rotulo"](self.levels[item])

    def reset(self):
        self.coins = 0.0
        self.levels = {item: 0.0 for item in ShopItem}
        self.purchases = {item: 0 for item in ShopItem}