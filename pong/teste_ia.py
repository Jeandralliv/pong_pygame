"""Teste isolado da raquete da IA. Rode de dentro da pasta pong:

    python teste_ia.py
"""

import inspect
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

import pygame
from pygame.math import Vector2

from levels import level_config
from settings import Settings
from entities.paddle import AIPaddle
from scenes.match import MatchScene


class BolaFalsa:
    """So o que a IA le: pos, velocity e radius."""

    def __init__(self, x, y, vx, vy):
        self.pos = Vector2(x, y)
        self.velocity = Vector2(vx, vy)
        self.radius = 8

    def passo(self, dt, area):
        self.pos += self.velocity * dt
        if self.pos.y < area.top + self.radius:
            self.pos.y = area.top + self.radius
            self.velocity.y = abs(self.velocity.y)
        elif self.pos.y > area.bottom - self.radius:
            self.pos.y = area.bottom - self.radius
            self.velocity.y = -abs(self.velocity.y)


def fonte(objeto):
    print("-" * 62)
    print(f"{objeto.__qualname__}:")
    try:
        print(inspect.getsource(objeto))
    except OSError:
        print("  (fonte indisponivel)")


def simular(titulo, pos_y, vy, frames=90):
    area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)
    bola = BolaFalsa(Settings.WIDTH - 420, pos_y, 320, vy)
    ia = AIPaddle(
        Settings.WIDTH - 40,
        area.centery,
        [bola],
        speed=420,
        reaction=0.85,
    )

    y0 = ia.rect.centery
    for _ in range(frames):
        bola.passo(1 / 60, area)
        ia.update(1 / 60, None, area)

    print(f"\n{titulo}")
    print(f"  bola y: {pos_y:.0f} -> {bola.pos.y:.0f}   vy {vy:.0f}")
    print(f"  IA   y: {y0} -> {ia.rect.centery}")
    print(f"  delta : {ia.rect.centery - y0}")
    return ia.rect.centery - y0


print("=" * 62)
print("CODIGO QUE ESTA NO DISCO")
for objeto in (
    AIPaddle.update,
    AIPaddle._target_y,
    MatchScene.reset_ball_set,
    MatchScene.hit_paddles,
):
    fonte(objeto)

print("=" * 62)
print("TESTES COM BOLA SINTETICA")
a = simular("A: bola fora do centro, horizontal", 120, 0)
b = simular("B: bola na altura do centro, horizontal", 300, 0)
c = simular("C: bola na altura do centro, diagonal", 300, 150)

base = Settings.DIFFICULTIES[1][1]
cfg = level_config(1, base["speed"], base["reaction"])
print("\n" + "=" * 62)
print("VALORES DA FASE 1")
print(f"  ai_speed    = {cfg.ai_speed}")
print(f"  ai_reaction = {cfg.ai_reaction}")
print(f"  PADDLE_SPEED = {Settings.PADDLE_SPEED}")