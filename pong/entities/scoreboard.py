"""Placar: estado dos pontos e sua renderização."""

import pygame

from settings import Settings


class Scoreboard:
    def __init__(self, font, color=Settings.FG_COLOR, position=None):
        self.font = font
        self.color = color
        self.position = position or (Settings.WIDTH // 2, 60)
        self.left = 0
        self.right = 0

    def reset(self):
        self.left = 0
        self.right = 0

    def add_point(self, side):
        if side == "left":
            self.left += 1
        else:
            self.right += 1

    def draw(self, surface):
        text = self.font.render(f"{self.left}    {self.right}", True, self.color)
        surface.blit(text, text.get_rect(center=self.position))