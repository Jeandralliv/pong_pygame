"""Barra de super: acumula carga, sobe de exigência e libera o efeito Magnus."""

import pygame

from settings import Settings


class SuperMeter:
    def __init__(self, side, capacity=None):
        self.side = side
        self.capacity = capacity or Settings.SUPER_START_CAPACITY
        self.charge = 0.0
        self.uses = 0

    @property
    def ready(self):
        return self.charge >= self.capacity

    @property
    def ratio(self):
        if self.capacity <= 0:
            return 0.0
        return min(1.0, self.charge / self.capacity)

    def add(self, amount):
        if amount <= 0 or self.ready:
            return
        self.charge = min(self.capacity, self.charge + amount)

    def add_hit(self):
        self.add(Settings.SUPER_GAIN_PER_HIT)

    def add_point(self):
        self.add(Settings.SUPER_GAIN_PER_POINT)

    def consume(self):
        """Zera a carga, sobe a exigência e confirma o uso."""
        if not self.ready:
            return False

        self.charge = 0.0
        self.uses += 1
        self.capacity = min(
            Settings.SUPER_CAPACITY_MAX,
            self.capacity + Settings.SUPER_CAPACITY_STEP,
        )
        return True

    def reset(self):
        self.capacity = Settings.SUPER_START_CAPACITY
        self.charge = 0.0
        self.uses = 0

    def text(self, hint=""):
        if self.ready:
            return f"SUPER PRONTO · {hint}" if hint else "SUPER PRONTO"
        return f"SUPER {int(self.charge)}/{self.capacity}"

    def draw_bar(self, surface, rect, active=False):
        pygame.draw.rect(surface, Settings.PANEL_COLOR, rect, border_radius=6)

        if self.ratio > 0:
            cheio = rect.inflate(-6, -6)
            cheio.width = max(1, int(cheio.width * self.ratio))

            if active:
                cor = Settings.MAGNUS_COLOR
            elif self.ready:
                pisca = (pygame.time.get_ticks() // 260) % 2 == 0
                cor = Settings.SUPER_READY_COLOR if pisca else Settings.SUPER_COLOR
            else:
                cor = Settings.SUPER_COLOR

            pygame.draw.rect(surface, cor, cheio, border_radius=5)

        borda = Settings.MAGNUS_COLOR if active else Settings.LINE_COLOR
        pygame.draw.rect(surface, borda, rect, width=1, border_radius=6)