"""Field: a quadra. Quinas, entalhes centrais, losango e colisoes."""

import pygame
from pygame.math import Vector2

from settings import Settings


class Field:
    def __init__(self, area, corner=0, diamond=0):
        self.area = area
        self.corner = 0
        self.diamond = 0
        self.set_corner(corner)
        self.set_diamond(diamond)

    # ---------- limites ----------
    @property
    def max_corner(self):
        return min(
            Settings.LEVEL_CORNER_MAX,
            self.area.width // 6,
            self.area.height // 3,
        )

    @property
    def max_diamond(self):
        return min(
            Settings.LEVEL_DIAMOND_MAX,
            self.area.width // 5,
            self.area.height // 3,
        )

    @property
    def diamond_radius_y(self):
        return int(self.diamond * Settings.LEVEL_DIAMOND_RATIO)

    def set_corner(self, px):
        self.corner = max(0, min(int(px), self.max_corner))

    def set_diamond(self, px):
        self.diamond = max(0, min(int(px), self.max_diamond))

    # ---------- geometria ----------
    def solids(self):
        """Solidos da quadra: 4 quinas, 2 entalhes centrais e o losango."""
        formas = []
        c = self.corner

        if c > 0:
            e, d = self.area.left, self.area.right
            t, b = self.area.top, self.area.bottom
            cx = self.area.centerx

            formas.append([(e, t), (e + c, t), (e, t + c)])
            formas.append([(d, t), (d - c, t), (d, t + c)])
            formas.append([(e, b), (e + c, b), (e, b - c)])
            formas.append([(d, b), (d - c, b), (d, b - c)])

            meia = max(1, int(c * Settings.MID_CORNER_SCALE))
            prof = meia
            formas.append([(cx - meia, t), (cx + meia, t), (cx, t + prof)])
            formas.append([(cx - meia, b), (cx + meia, b), (cx, b - prof)])

        if self.diamond > 0:
            cx, cy = self.area.center
            rw = self.diamond
            rh = self.diamond_radius_y
            formas.append([
                (cx, cy - rh),
                (cx + rw, cy),
                (cx, cy + rh),
                (cx - rw, cy),
            ])

        return formas

    def obstacle_rects(self, margin=0):
        """Caixas que envolvem cada solido, para evitar nascer bloco em cima."""
        caixas = []
        for forma in self.solids():
            xs = [p[0] for p in forma]
            ys = [p[1] for p in forma]
            caixa = pygame.Rect(
                min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
            )
            if margin:
                caixa = caixa.inflate(margin * 2, margin * 2)
            caixas.append(caixa)
        return caixas

    # ---------- colisao ----------
    def resolve_ball(self, ball):
        for forma in self.solids():
            self._resolve_polygon(ball, forma)

    def _resolve_polygon(self, ball, pontos):
        """Circulo contra poligono convexo, com distancia assinada.

        A direcao para fora vem do centroide em direcao ao ponto mais
        proximo. Assim nao existe ambiguidade quando o centro da bola cai
        exatamente sobre a borda (caso em que o teste de "ponto dentro"
        falhava e empurrava a bola para dentro do solido).
        """
        vetores = [Vector2(p) for p in pontos]
        n = len(vetores)
        centroide = sum(vetores, Vector2()) / n

        melhor_dist = None
        melhor_ponto = None

        for i in range(n):
            a = vetores[i]
            b = vetores[(i + 1) % n]
            aresta = b - a
            denom = aresta.length_squared()

            if denom == 0:
                q = Vector2(a)
            else:
                t = max(0.0, min(1.0, (ball.pos - a).dot(aresta) / denom))
                q = a + aresta * t

            d = ball.pos.distance_to(q)
            if melhor_dist is None or d < melhor_dist:
                melhor_dist = d
                melhor_ponto = q

        if melhor_dist is None:
            return

        fora = melhor_ponto - centroide
        if fora.length_squared() < 1e-9:
            return
        fora = fora.normalize()

        # positiva fora do solido, negativa dentro
        assinada = (ball.pos - melhor_ponto).dot(fora)
        penetracao = ball.radius - assinada

        if penetracao <= 0:
            return

        ball.pos += fora * penetracao

        vn = ball.velocity.dot(fora)
        if vn < 0:
            ball.velocity -= 2 * vn * fora

    # ---------- desenho ----------
    def draw(self, surface):
        for forma in self.solids():
            if len(forma) == 3:
                preenchimento = Settings.CORNER_COLOR
                borda = Settings.CORNER_EDGE
            else:
                preenchimento = Settings.DIAMOND_COLOR
                borda = Settings.DIAMOND_EDGE

            pygame.draw.polygon(surface, preenchimento, forma)
            pygame.draw.polygon(surface, borda, forma, width=2)