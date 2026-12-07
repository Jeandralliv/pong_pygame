"""Bola: posição, velocidade própria, quique nas paredes e divisão."""

import math
import random

import pygame
from pygame.math import Vector2

from settings import Settings


class Ball:
    last_hit_side = None      # "left" / "right" — padrao da classe
    def __init__(
        self,
        center,
        radius=Settings.BALL_RADIUS,
        speed=Settings.BALL_SPEED,
        color=Settings.BALL_COLOR,
        max_speed=None,
    ):
        self.radius = radius
        self.base_speed = speed
        self.speed_factor = 1.0
        self.max_speed = (
            max_speed if max_speed is not None else Settings.BALL_MAX_SPEED
        )
        self.accel = Settings.BALL_ACCEL
        self.color = color

        self.spawn = Vector2(center)
        self.pos = Vector2(center)
        self.velocity = Vector2(0, 0)
        self.last_hit_side = None      # "left" / "right"

    @property
    def rect(self):
        rect = pygame.Rect(0, 0, self.radius * 2, self.radius * 2)
        rect.center = (round(self.pos.x), round(self.pos.y))
        return rect

    @property
    def max_speed_now(self):
        return min(
            self.max_speed * self.speed_factor,
            Settings.BALL_HARD_MAX_SPEED,
        )

    def reset(self, direction=1):
        self.pos.xy = self.spawn.xy
        angle = math.radians(random.uniform(-25, 25))
        velocidade = min(
            self.base_speed * self.speed_factor,
            Settings.BALL_HARD_MAX_SPEED,
        )
        self.velocity = (
            Vector2(math.cos(angle) * direction, math.sin(angle)) * velocidade
        )

    def stop(self):
        self.pos.xy = self.spawn.xy
        self.velocity.xy = (0.0, 0.0)

    def clone(self):
        """Segunda bola: mesma posição e velocidade, componente Y espelhada."""
        outra = Ball(
            (self.pos.x, self.pos.y),
            radius=self.radius,
            speed=self.base_speed,
            color=self.color,
            max_speed=self.max_speed,
        )
        outra.speed_factor = self.speed_factor
        outra.last_hit_side = self.last_hit_side

        vy = -self.velocity.y
        if abs(vy) < 60:
            vy = -120 if self.velocity.y >= 0 else 120
        outra.velocity = Vector2(self.velocity.x, vy)
        return outra

    def scale_speed(self, multiplier, ceil):
        if self.velocity.length() == 0:
            return
        alvo = min(self.velocity.length() * multiplier, ceil)
        self.velocity.scale_to_length(alvo)

    def integrate(self, dt):
        """Só move. Quem resolve as colisões é a cena, que conhece a quadra."""
        self.pos += self.velocity * dt

    def bounce_walls(self, area):
        topo = area.top + self.radius
        base = area.bottom - self.radius

        if self.pos.y <= topo:
            self.pos.y = topo
            self.velocity.y = abs(self.velocity.y)
        elif self.pos.y >= base:
            self.pos.y = base
            self.velocity.y = -abs(self.velocity.y)

    def update(self, dt, area):
        self.integrate(dt)
        self.bounce_walls(area)

    def draw(self, surface):
        pygame.draw.circle(
            surface,
            self.color,
            (round(self.pos.x), round(self.pos.y)),
            self.radius,
        )