"""Blocos destrutíveis: dureza, cor por dureza e número no centro."""

import pygame

from settings import Settings


class Block:
    def __init__(
        self,
        x,
        y,
        durability,
        width=Settings.BLOCK_W,
        height=Settings.BLOCK_H,
    ):
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (x, y)
        self.durability = max(
            Settings.BLOCK_MIN_DURABILITY,
            min(durability, Settings.BLOCK_MAX_DURABILITY),
        )

    @property
    def color(self):
        return Settings.BLOCK_COLORS.get(self.durability, Settings.FG_COLOR)

    def hit(self):
        """Registra um impacto. Devolve True quando o bloco quebra."""
        self.durability = max(0, self.durability - 1)
        return self.durability == 0

    def draw(self, surface, font):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=5)
        pygame.draw.rect(surface, Settings.BG_COLOR, self.rect, width=2, border_radius=5)

        texto = font.render(str(self.durability), True, Settings.BG_COLOR)
        surface.blit(texto, texto.get_rect(center=self.rect.center))