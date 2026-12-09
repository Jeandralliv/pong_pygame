"""Bola: posição, velocidade própria, quique nas paredes e divisão."""

import math
import random

import pygame
from pygame.math import Vector2

from settings import Settings


class Ball:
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
        """Volta ao ponto de saque, respeitando o teto do nivel e o sinal."""
        self.pos.xy = self.spawn.xy
        self.last_hit_side = None

        sentido = 1.0 if direction >= 0 else -1.0
        angulo = math.radians(random.uniform(12.0, 28.0))
        if random.random() < 0.5:
            angulo = -angulo

        velocidade = min(
            self.base_speed * self.speed_factor,
            self.max_speed_now,
        )
        self.velocity = (
            Vector2(sentido * math.cos(angulo), math.sin(angulo)) * velocidade
        )

    def stop(self):
        self.pos.xy = self.spawn.xy
        self.velocity.xy = (0.0, 0.0)

    def clone(self):
        """Segunda bola: mesma posicao, desvio garantido e velocidade intacta."""
        outra = Ball(
            (self.pos.x, self.pos.y),
            radius=self.radius,
            speed=self.base_speed,
            color=self.color,
            max_speed=self.max_speed,
        )
        outra.speed_factor = self.speed_factor
        outra.last_hit_side = self.last_hit_side
        outra.spawn = Vector2(self.spawn)

        velocidade = self.velocity.length()
        if velocidade < 1e-6:
            outra.velocity = Vector2(0.0, 0.0)
            return outra

        horizontal = 1.0 if self.velocity.x >= 0 else -1.0
        vertical = -1.0 if self.velocity.y >= 0 else 1.0

        # no minimo 25% da velocidade em Y, sem mexer no modulo total
        seno = min(max(0.25, abs(self.velocity.y) / velocidade), 0.95)
        cosseno = math.sqrt(1.0 - seno * seno)

        outra.velocity = (
            Vector2(horizontal * cosseno, vertical * seno) * velocidade
        )
        return outra

    def scale_speed(self, multiplier, ceil):
        velocidade = self.velocity.length()
        if velocidade < 1e-6:
            return
        self.velocity.scale_to_length(min(velocidade * multiplier, ceil))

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