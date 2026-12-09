"""Raquetes: base, teclado, gamepad e computador."""

import pygame

from settings import Settings

MIN_ALTURA = 18
ESCALA_MIN = 0.5
ESCALA_MAX = 2.0
PASSO_MINIMO_IA = 0.15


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
        self.spawn = (int(x), int(y))
        self.color = tuple(color)

        self.speed = speed
        self.rect.center = self.spawn
        self.height_scale = 1.0

        # posicao vertical em float: o rect so guarda inteiros, e o
        # movimento fino (analogico, IA lenta) se perderia no arredondamento
        self._y = float(self.rect.centery)

    # ---------- configuracao ----------
    def reset(self):
        """Volta ao lugar de origem. A altura NAO muda: ela vem da loja."""
        self.rect.center = self.spawn
        self._y = float(self.rect.centery)

    def set_height_scale(self, scale):
        """Altura absoluta em torno do centro. 1.0 = tamanho original.

        E absoluta de proposito: chamar duas vezes com 1.2 da 20% maior,
        nao 44%. Escala multiplicativa cresce a cada partida ate virar bug.
        """
        try:
            scale = float(scale)
        except (TypeError, ValueError):
            return

        scale = max(ESCALA_MIN, min(ESCALA_MAX, scale))
        centro = self.rect.centery

        self.rect.height = max(
            MIN_ALTURA, int(round(Settings.PADDLE_H * scale))
        )
        self.rect.centery = centro

        # guarda o valor realmente aplicado, nao o pedido
        self.height_scale = self.rect.height / Settings.PADDLE_H
        self._y = float(self.rect.centery)

    def set_color(self, color):
        """Cor da raquete. None mantem a atual."""
        if color is None:
            return
        self.color = tuple(color)

    # ---------- movimento ----------
    def move(self, dy, dt, area):
        if dy:
            self._y += dy * self.speed * dt
        self._apply(area)

    def _apply(self, area):
        """Prende o _y nos limites SEM perder a fracao acumulada."""
        metade = self.rect.height / 2
        menor = area.top + metade
        maior = area.bottom - metade
        if maior < menor:
            maior = menor

        if self._y < menor:
            self._y = float(menor)
        elif self._y > maior:
            self._y = float(maior)

        self.rect.centery = int(round(self._y))

    def _clamp(self, area):
        self._apply(area)
        
    # ---------- loop ----------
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
        if keys is None:
            return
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
        if self.joystick is None:
            return 0.0

        try:
            if self.joystick.get_numaxes() <= self.axis:
                return 0.0
            valor = self.joystick.get_axis(self.axis)
        except pygame.error:
            return 0.0

        if self.invert:
            valor = -valor
        if abs(valor) < self.deadzone:
            return 0.0

        # curva nao linear: controle fino perto do centro, rapido nas pontas
        sinal = 1.0 if valor > 0 else -1.0
        return sinal * (abs(valor) ** 1.7)

    def _read_hat(self):
        if self.joystick is None:
            return 0.0

        try:
            if self.joystick.get_numhats() == 0:
                return 0.0
            _, hy = self.joystick.get_hat(0)
        except pygame.error:
            return 0.0

        return -hy if not self.invert else hy


class AIPaddle(Paddle):
    """Raquete do computador. A velocidade vem da dificuldade escolhida."""

    def __init__(self, x, y, balls, reaction=0.85, tolerance=8, **kwargs):
        super().__init__(x, y, **kwargs)
        self.balls = balls          # lista compartilhada, mutada pela partida
        self.reaction = float(reaction)
        self.tolerance = tolerance

        if not self.speed:
            self.speed = Settings.PADDLE_SPEED

    def update(self, dt, keys, area):
        alvo = self._target_y(area)

        if alvo is None:
            # nenhuma bola vindo: volta devagar ao centro em vez de congelar
            diff = area.centery - self.rect.centery
            if abs(diff) <= self.tolerance:
                return
            direcao = 1.0 if diff > 0 else -1.0
            self.move(direcao * 0.25, dt, area)
            return

        diff = alvo - self.rect.centery
        if abs(diff) <= self.tolerance:
            return

        direcao = 1.0 if diff > 0 else -1.0
        intensidade = min(1.0, abs(diff) / 90.0) * self.reaction
        passo = max(0.15, min(1.0, intensidade))
        self.move(direcao * passo, dt, area)

    def _target_y(self, area):
        """Y da bola mais ameacante. None quando nenhuma vem para este lado."""
        alvo = None
        mais_perto = -1.0
        for ball in self.balls or ():
            if ball.velocity.x <= 0:
                continue
            if ball.pos.x > mais_perto:
                mais_perto = ball.pos.x
                alvo = ball.pos.y
        return alvo