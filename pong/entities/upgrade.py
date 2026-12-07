"""Upgrades sorteados quando um bloco quebra."""

from enum import Enum

import pygame

from settings import Settings


class UpgradeType(Enum):
    SPLIT = "split"
    SPEED = "speed"
    SHRINK = "shrink"


# tipo -> (título do aviso, subtítulo, cor)
UPGRADE_INFO = {
    UpgradeType.SPLIT: ("BOLA DUPLA", "A bola se dividiu em duas", (168, 130, 255)),
    UpgradeType.SPEED: ("VELOCIDADE x2", "A bola ficou duas vezes mais rápida", (255, 210, 90)),
    UpgradeType.SHRINK: ("GOL REDUZIDO", "O gol ficou menor por 30 segundos", (255, 110, 140)),
}

SYMBOLS = {"split": "2", "speed": "»", "shrink": "G"}


class UpgradeDrop:
    def __init__(self, center, kind, delay=Settings.UPGRADE_PICKUP_DELAY):
        self.kind = kind
        self.color = UPGRADE_INFO[kind][2]
        self.delay = delay
        self.age = 0.0

        self.rect = pygame.Rect(0, 0, 34, 34)
        self.rect.center = center

    @property
    def collectible(self):
        return self.age >= self.delay

    def update(self, dt):
        self.age += dt

    def draw(self, surface, font):
        # pulso discreto para chamar atenção
        extra = 2 if int(self.age * 6) % 2 == 0 else 0
        rect = self.rect.inflate(extra * 2, extra * 2)

        pontos = [
            (rect.centerx, rect.top),
            (rect.right, rect.centery),
            (rect.centerx, rect.bottom),
            (rect.left, rect.centery),
        ]
        pygame.draw.polygon(surface, self.color, pontos)
        pygame.draw.polygon(surface, Settings.BG_COLOR, pontos, width=2)

        simbolo = font.render(SYMBOLS[self.kind.value], True, Settings.BG_COLOR)
        surface.blit(simbolo, simbolo.get_rect(center=self.rect.center))