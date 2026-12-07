"""Raquetes: base, teclado, gamepad e computador."""

import pygame

from settings import Settings


class Paddle:
    def __init__(
        self,
        x,
        y,
        width=Settings.PADDLE_W,
        height=Settings.PADDLE_H,
        color=Settings.FG_COLOR,
        speed=Settings.PADDLE_SPEED,
    ):
        self.rect = pygame.Rect(0, 0, width, height)
        self.spawn = (x, y)
        self.color = color
        self.speed = speed
        self.rect.center = self.spawn
        self.height_scale = 1.0

    def reset(self):
        self.rect.center = self.spawn

    def set_height_scale(self, scale):
        """Redimensiona a altura mantendo o centro. 1.0 = tamanho original."""
        scale = max(0.5, min(2.0, float(scale)))
        centro = self.rect.center
        self.height_scale = scale
        self.rect.height = max(18, int(round(Settings.PADDLE_H * scale)))
        self.rect.centery = centro[1]

    def move(self, dy, dt, area):
        if dy == 0:
            return
        self.rect.y = round(self.rect.y + dy * self.speed * dt)
        self._clamp(area)

    def _clamp(self, area):
        self.rect.top = max(area.top, self.rect.top)
        self.rect.bottom = min(area.bottom, self.rect.bottom)

    def update(self, dt, keys, area):
        """Base: raquete parada. As filhas sobrescrevem."""
        pass

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=7)


class HumanPaddle(Paddle):
    """Duas teclas: uma sobe, outra desce."""

    def __init__(self, x, y, up_key, down_key, **kwargs):
        super().__init__(x, y, **kwargs)
        self.up_key = up_key
        self.down_key = down_key

    def update(self, dt, keys, area):
        dy = keys[self.down_key] - keys[self.up_key]
        self.move(dy, dt, area)


class GamepadPaddle(Paddle):
    """Analógico esquerdo (eixo Y) com fallback para o direcional."""

    def __init__(
        self,
        x,
        y,
        joystick,
        axis=Settings.GAMEPAD_AXIS,
        deadzone=Settings.GAMEPAD_DEADZONE,
        invert=False,
        **kwargs,
    ):
        super().__init__(x, y, **kwargs)
        self.joystick = joystick
        self.axis = axis
        self.deadzone = deadzone
        self.invert = invert

    def update(self, dt, keys, area):
        dy = self._read_axis()
        if dy == 0:
            dy = self._read_hat()
        self.move(dy, dt, area)

    def _read_axis(self):
        if self.joystick is None or self.joystick.get_numaxes() <= self.axis:
            return 0.0

        valor = self.joystick.get_axis(self.axis)
        if self.invert:
            valor = -valor
        if abs(valor) < self.deadzone:
            return 0.0

        # curva não linear: controle fino perto do centro, rápido nas pontas
        sinal = 1.0 if valor > 0 else -1.0
        return sinal * (abs(valor) ** 1.7)

    def _read_hat(self):
        if self.joystick is None or self.joystick.get_numhats() == 0:
            return 0.0
        _, hy = self.joystick.get_hat(0)
        return -hy if not self.invert else hy


class AIPaddle(Paddle):
    """Raquete do computador. A velocidade vem da dificuldade escolhida."""

    def __init__(self, x, y, balls, reaction=0.85, tolerance=8, **kwargs):
        super().__init__(x, y, **kwargs)
        self.balls = balls          # lista compartilhada, mutada pela partida
        self.reaction = reaction
        self.tolerance = tolerance

    def update(self, dt, keys, area):
        alvo = self._target_y(area)
        diff = alvo - self.rect.centery

        if abs(diff) <= self.tolerance:
            return

        direcao = 1.0 if diff > 0 else -1.0
        intensidade = min(1.0, abs(diff) / 90.0) * self.reaction
        self.move(direcao * intensidade, dt, area)

    def _target_y(self, area):
        # entre as bolas que vêm na direção dela, persegue a mais próxima
        alvo = None
        mais_perto = -1.0
        for ball in self.balls:
            if ball.velocity.x <= 0:
                continue
            if ball.pos.x > mais_perto:
                mais_perto = ball.pos.x
                alvo = ball.pos.y
        return alvo if alvo is not None else area.centery