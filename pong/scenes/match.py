"""Partida: loop, quinas, colisoes, blocos, upgrades, super e fases."""

import math
import random

import pygame
from pygame.math import Vector2

from entities import (
    UPGRADE_INFO,
    AIPaddle,
    Ball,
    Block,
    Field,
    GamepadPaddle,
    HumanPaddle,
    Scoreboard,
    SuperMeter,
    UpgradeDrop,
    UpgradeType,
)
from entities.shop import ShopItem, draw_coin, format_coins
from levels import level_config
from scenes.base import Scene
from settings import Settings


class MatchScene(Scene):
    # teclas do super quando o jogador esta no teclado
    SUPER_KEY_LEFT = pygame.K_e
    SUPER_KEY_RIGHT = pygame.K_RCTRL

    def __init__(
        self,
        game,
        mode="versus",
        difficulty=None,
        difficulty_name="",
        phase=1,
    ):
        super().__init__(game)
        self.mode = mode
        self.area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)        
        self.font_big = game.font_big
        self.font_small = game.font_small
        self.font_block = pygame.font.Font(None, 22)
        self.font_banner = pygame.font.Font(None, 34)
        self.font_hud = pygame.font.Font(None, 22)

        self.state = "ready"        # ready | playing | paused | over
        self.message = "Start ou ESPAÇO para começar"

        self.difficulty = difficulty or Settings.DIFFICULTIES[1][1]
        self.difficulty_name = difficulty_name or Settings.DIFFICULTIES[1][0]
        self.phase = max(1, phase) if mode == "solo" else 1
        self.level = level_config(
            self.phase, self.difficulty["speed"], self.difficulty["reaction"]
        )

        # ----- estado dos upgrades (precisa existir antes das bolas) -----
        self.speed_factor = 1.0
        self.shrink_timer = 0.0
        self.block_timer = Settings.BLOCK_SPAWN_INTERVAL
        self.blocks = []
        self.drops = []
        self.flash_timer = 0.0
        self.banner_timer = 0.0
        self.banner_title = ""
        self.banner_sub = ""
        self.banner_color = Settings.ACCENT

        # ----- super -----
        self.supers = {
            "left": SuperMeter("left"),
            "right": SuperMeter("right"),
        }
        self.magnus_timer = 0.0
        self.magnus_sign = 1
        self.magnus_owner = None
        self.super_banner_timer = 0.0
        self.super_banner_title = ""
        self.super_banner_sub = ""
        self.ai_super_delay = 0.0

        self.score = Scoreboard(self.font_big)
        self.field = Field(
            self.area, corner=self.level.corner, diamond=self.level.diamond
        )

        # a lista precisa existir antes das raquetes: a IA guarda a referencia
        self.balls = []

        cx_left = Settings.PADDLE_MARGIN + Settings.PADDLE_W // 2
        cx_right = Settings.WIDTH - Settings.PADDLE_MARGIN - Settings.PADDLE_W // 2
        cy = self.area.centery

        # ----- jogador 1: gamepad (ou W/S sem controle) -----
        if game.joystick is not None:
            self.left = GamepadPaddle(cx_left, cy, game.joystick)
            self.left_label = "P1 · gamepad"
        else:
            self.left = HumanPaddle(cx_left, cy, pygame.K_w, pygame.K_s)
            self.left_label = "P1 · W/S"

        # ----- jogador 2: computador ou teclado -----
        if mode == "solo":
            self.right = AIPaddle(
                cx_right,
                cy,
                self.balls,
                speed=self.level.ai_speed,
                reaction=self.level.ai_reaction,
            )
            self.right_label = f"CPU · {self.difficulty_name} · fase {self.phase}"
        else:
            self.right = HumanPaddle(cx_right, cy, pygame.K_UP, pygame.K_DOWN)
            self.right_label = "P2 · ↑/↓"

        self.apply_shop_bonuses()
        self.reset_ball_set(1)

    def reset_ball_set(self, direction):
        """Limpa e reusa a MESMA lista: a IA guarda essa referencia."""
        self.balls.clear()
        nova = self.make_ball(self.spawn_point(direction))
        nova.reset(direction)
        self.aplicar_angulo_inicial(nova)
        self.balls.append(nova)

    def aplicar_angulo_inicial(self, ball, minimo=14, maximo=34):
        """Bola sem componente vertical nunca obriga a IA a se mexer."""
        velocidade = ball.velocity.length()
        if velocidade < 1.0:
            velocidade = getattr(ball, "base_speed", None) or Settings.BALL_SPEED

        angulo = math.radians(random.uniform(minimo, maximo))
        if random.random() < 0.5:
            angulo = -angulo

        sentido = 1.0 if ball.velocity.x >= 0 else -1.0
        ball.velocity = (
            Vector2(sentido * math.cos(angulo), math.sin(angulo)) * velocidade
        )

    # ---------- som ----------
    def play_sound(self, nome):
        """Toca um som se o audio existir. Nunca derruba a partida."""
        audio = getattr(self.game, "audio", None)
        if audio is not None:
            audio.play(nome)

    @staticmethod
    def mudou_direcao(ball, antes, tolerancia=1e-6):
        """Detecta reflexao comparando a velocidade de antes e depois."""
        return (
            abs(ball.velocity.x - antes[0]) > tolerancia
            or abs(ball.velocity.y - antes[1]) > tolerancia
        )

    # ---------- loja aplicada as raquetes ----------
    def apply_shop_bonuses(self):
        """Altura e cor de cada raquete: melhoria da loja + modelo equipado."""
        for paddle, side in ((self.left, "left"), (self.right, "right")):
            loja = self.shop_for(side)

            escala = loja.height_scale()
            if abs(escala - 1.0) > 1e-6:
                paddle.set_height_scale(escala)

            if hasattr(paddle, "set_color"):
                paddle.set_color(
                    loja.paddle_color(self.game.paddle_color_rgb())
                )

    # ---------- entrada ----------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.to_menu()
            elif event.key == pygame.K_SPACE:
                self.press_start()
            elif event.key == pygame.K_r:
                self.restart()
            elif event.key == self.SUPER_KEY_LEFT:
                self.try_activate_super("left")
            elif event.key == self.SUPER_KEY_RIGHT:
                self.try_activate_super("right")

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == Settings.GAMEPAD_START_BUTTON:
                self.press_start()
            elif event.button == Settings.GAMEPAD_BACK_BUTTON:
                self.game.to_menu()
            elif event.button == Settings.SUPER_GAMEPAD_BUTTON:
                self.try_activate_super("left")

    def press_start(self):
        if self.state == "ready":
            self.begin()
        elif self.state == "paused":
            self.state = "playing"
            self.message = ""
        elif self.state == "playing":
            self.state = "paused"
            self.message = "PAUSADO — Start ou ESPAÇO para continuar"
        elif self.state == "over":
            self.restart()
            self.begin()

    def begin(self):
        self.reset_ball_set(random.choice((-1, 1)))
        self.state = "playing"
        self.message = ""

    def restart(self):
        self.score.reset()
        self.left.reset()
        self.right.reset()
        self.blocks.clear()
        self.drops.clear()
        self.block_timer = Settings.BLOCK_SPAWN_INTERVAL
        self.shrink_timer = 0.0
        self.speed_factor = 1.0
        self.flash_timer = 0.0
        self.banner_timer = 0.0
        self.supers["left"].reset()
        self.supers["right"].reset()
        self.magnus_timer = 0.0
        self.magnus_owner = None
        self.magnus_sign = 1
        self.super_banner_timer = 0.0
        self.ai_super_delay = 0.0
        self.reset_ball_set(1)
        for ball in self.balls:
            ball.stop()
        self.state = "ready"
        self.message = "Start ou ESPAÇO para começar"

    # ---------- atualizacao ----------
    def sync_ball_lists(self):
        """Garante que as raquetes de IA apontem para a lista atual de bolas."""
        for paddle in (self.left, self.right):
            if hasattr(paddle, "balls") and paddle.balls is not self.balls:
                paddle.balls = self.balls

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.left.update(dt, keys, self.area)
        self.right.update(dt, keys, self.area)
        self.sync_ball_lists()

        self.update_timers(dt)
        if self.state != "playing":
            return

        self.update_ai_super(dt)
        self.update_blocks(dt)
        self.update_drops(dt)
        self.update_balls(dt)

    def update_timers(self, dt):
        self.flash_timer = max(0.0, self.flash_timer - dt)
        self.banner_timer = max(0.0, self.banner_timer - dt)
        self.shrink_timer = max(0.0, self.shrink_timer - dt)
        self.super_banner_timer = max(0.0, self.super_banner_timer - dt)
        self.magnus_timer = max(0.0, self.magnus_timer - dt)
        if self.magnus_timer <= 0:
            self.magnus_owner = None

    # ---------- super ----------
    def try_activate_super(self, side):
        if self.state != "playing":
            return False
        if not self.supers[side].consume():
            return False

        # sentido da curva: fixo por lado, para o jogador poder aprender
        self.magnus_sign = 1 if side == "left" else -1
        self.magnus_timer = Settings.MAGNUS_DURATION
        self.magnus_owner = side
        self.show_super_banner(side)
        self.play_sound("super")
        return True

    def show_super_banner(self, side):
        quem = self.left_label if side == "left" else self.right_label
        self.super_banner_title = "EFEITO MAGNUS"
        self.super_banner_sub = f"{quem} ativou o super"
        self.super_banner_timer = Settings.SUPER_BANNER_TIME
        self.flash_timer = Settings.UPGRADE_FLASH_TIME

    def update_ai_super(self, dt):
        if self.mode != "solo":
            return
        meter = self.supers["right"]
        if not meter.ready:
            self.ai_super_delay = 0.0
            return
        self.ai_super_delay += dt
        if self.ai_super_delay >= Settings.AI_SUPER_DELAY:
            self.try_activate_super("right")
            self.ai_super_delay = 0.0

    def apply_magnus(self, ball, dt):
        """Curva a bola sem mudar a velocidade dela."""
        if self.magnus_timer <= 0:
            return

        velocidade = ball.velocity.length()
        if velocidade < 1.0:
            return

        perpendicular = Vector2(-ball.velocity.y, ball.velocity.x)
        perpendicular.scale_to_length(1.0)

        empuxo = Settings.MAGNUS_STRENGTH * self.magnus_sign * dt
        nova = ball.velocity + perpendicular * empuxo
        nova.scale_to_length(velocidade)
        ball.velocity = nova

    # ---------- blocos ----------
    def update_blocks(self, dt):
        self.block_timer -= dt
        if self.block_timer <= 0:
            self.block_timer = Settings.BLOCK_SPAWN_INTERVAL
            self.spawn_blocks()

    def spawn_blocks(self):
        quantidade = random.randint(
            Settings.BLOCK_SPAWN_MIN, Settings.BLOCK_SPAWN_MAX
        )
        for _ in range(quantidade):
            posicao = self.find_block_spot()
            if posicao is None:
                break
            dureza = random.randint(
                Settings.BLOCK_MIN_DURABILITY, Settings.BLOCK_MAX_DURABILITY
            )
            self.blocks.append(Block(posicao[0], posicao[1], dureza))

    def find_block_spot(self, tentativas=24):
        margem = Settings.BLOCK_FIELD_MARGIN
        obstaculos = self.field.obstacle_rects(16)

        for _ in range(tentativas):
            x = random.randint(
                self.area.left + margem, self.area.right - margem
            )
            y = random.randint(
                self.area.top + Settings.BLOCK_H + 30,
                self.area.bottom - Settings.BLOCK_H - 30,
            )
            novo = pygame.Rect(0, 0, Settings.BLOCK_W, Settings.BLOCK_H)
            novo.center = (x, y)

            if any(
                novo.colliderect(b.rect.inflate(18, 18)) for b in self.blocks
            ):
                continue
            if any(
                novo.colliderect(ball.rect.inflate(40, 40))
                for ball in self.balls
            ):
                continue
            if any(novo.colliderect(obst) for obst in obstaculos):
                continue
            return (x, y)

        return None

    def add_super(self, ball, amount):
        """Credita no super de quem tocou a bola por ultimo."""
        if amount <= 0 or ball.last_hit_side is None:
            return
        self.supers[ball.last_hit_side].add(amount)

    def hit_blocks(self, ball):
        for block in list(self.blocks):
            if not ball.rect.colliderect(block.rect):
                continue

            self.reflect_off_rect(ball, block.rect)
            self.add_super(ball, Settings.SUPER_GAIN_BLOCK_HIT)
            self.play_sound("block")

            if block.hit():
                self.blocks.remove(block)
                self.add_super(ball, Settings.SUPER_GAIN_BLOCK_DESTROYED)

                if ball.last_hit_side is not None:
                    self.shop_for(ball.last_hit_side).add_coins(
                        Settings.COIN_PER_BLOCK
                    )
                    self.play_sound("coin")

                self.drop_upgrade(block.rect.center)
            break

    def reflect_off_rect(self, ball, rect):
        overlap_x = (
            min(ball.rect.right, rect.right) - max(ball.rect.left, rect.left)
        )
        overlap_y = (
            min(ball.rect.bottom, rect.bottom) - max(ball.rect.top, rect.top)
        )

        if overlap_x < overlap_y:
            if ball.pos.x < rect.centerx:
                ball.pos.x = rect.left - ball.radius
                ball.velocity.x = -abs(ball.velocity.x)
            else:
                ball.pos.x = rect.right + ball.radius
                ball.velocity.x = abs(ball.velocity.x)
        else:
            if ball.pos.y < rect.centery:
                ball.pos.y = rect.top - ball.radius
                ball.velocity.y = -abs(ball.velocity.y)
            else:
                ball.pos.y = rect.bottom + ball.radius
                ball.velocity.y = abs(ball.velocity.y)

    # ---------- upgrades ----------
    def update_drops(self, dt):
        for drop in self.drops:
            drop.update(dt)

    def drop_upgrade(self, center):
        tipo = random.choice(list(UpgradeType))
        self.drops.append(UpgradeDrop(center, tipo))

    def collect_drops(self, ball):
        for drop in list(self.drops):
            if not drop.collectible:
                continue
            if ball.rect.colliderect(drop.rect):
                self.drops.remove(drop)
                self.add_super(ball, Settings.SUPER_GAIN_UPGRADE)
                self.apply_upgrade(drop.kind, ball)
                self.play_sound("coin")

    def apply_upgrade(self, kind, ball):
        if kind is UpgradeType.SPLIT:
            if len(self.balls) < Settings.BALL_MAX_COUNT:
                self.balls.append(ball.clone())
                self.show_banner(kind)
            else:
                self.show_banner(kind, "Limite de bolas já atingido")

        elif kind is UpgradeType.SPEED:
            self.speed_factor = min(
                self.speed_factor * Settings.UPGRADE_SPEED_MULTIPLIER,
                Settings.BALL_HARD_MAX_SPEED / Settings.BALL_SPEED,
            )
            for outra in self.balls:
                outra.speed_factor = self.speed_factor
                outra.scale_speed(
                    Settings.UPGRADE_SPEED_MULTIPLIER,
                    Settings.BALL_HARD_MAX_SPEED,
                )
            self.show_banner(kind)

        elif kind is UpgradeType.SHRINK:
            self.shrink_timer = Settings.UPGRADE_DURATION
            self.show_banner(kind)

    def show_banner(self, kind, subtitle=None):
        titulo, padrao, cor = UPGRADE_INFO[kind]
        self.banner_title = titulo
        self.banner_sub = subtitle or padrao
        self.banner_color = cor
        self.banner_timer = Settings.UPGRADE_BANNER_TIME
        self.flash_timer = Settings.UPGRADE_FLASH_TIME

    # ---------- bolas ----------
    def update_balls(self, dt):
        for ball in list(self.balls):
            ball.integrate(dt)
            self.quebrar_horizontal(ball)
            self.apply_magnus(ball, dt)
            self.apply_magnet(ball, dt)

            antes = (ball.velocity.x, ball.velocity.y)
            self.field.resolve_ball(ball)
            if self.mudou_direcao(ball, antes):
                self.play_sound("wall")

            antes = (ball.velocity.x, ball.velocity.y)
            ball.bounce_walls(self.area)
            if self.mudou_direcao(ball, antes):
                self.play_sound("wall")

            self.handle_walls_and_goal(ball)
            if self.game.scene is not self:
                return
            if ball not in self.balls:
                continue

            self.hit_blocks(ball)
            self.hit_paddles(ball)
            self.collect_drops(ball)

    def handle_walls_and_goal(self, ball):
        esquerda = self.area.left + ball.radius
        direita = self.area.right - ball.radius

        if ball.pos.x <= esquerda and ball.velocity.x < 0:
            if self.is_goal_opening(ball.pos.y):
                self.point_to("right")
                return
            ball.pos.x = esquerda
            ball.velocity.x = abs(ball.velocity.x)
            self.play_sound("wall")

        elif ball.pos.x >= direita and ball.velocity.x > 0:
            if self.is_goal_opening(ball.pos.y):
                self.point_to("left")
                return
            ball.pos.x = direita
            ball.velocity.x = -abs(ball.velocity.x)
            self.play_sound("wall")

    def is_goal_opening(self, y):
        if self.shrink_timer <= 0:
            return True
        return (
            abs(y - self.area.centery) <= Settings.GOAL_SHRINK_HEIGHT / 2
        )

    def hit_paddles(self, ball):
        for paddle, side in ((self.left, "left"), (self.right, "right")):
            if not ball.rect.colliderect(paddle.rect):
                continue

            indo_para_raquete = (
                ball.velocity.x < 0 and side == "left"
            ) or (ball.velocity.x > 0 and side == "right")
            if not indo_para_raquete:
                continue

            offset = (ball.pos.y - paddle.rect.centery) / (
                paddle.rect.height / 2
            )
            offset = max(-1.0, min(1.0, offset))

            angle = math.radians(Settings.MAX_BOUNCE_ANGLE) * offset
        # sem angulo minimo o rebote de centro devolve a bola na horizontal
            minimo = math.radians(10)
            if abs(angle) < minimo:
                if abs(ball.pos.y - paddle.rect.centery) < 1.0:
                    lado = random.choice((-1.0, 1.0))
                else:
                    lado = 1.0 if ball.pos.y > paddle.rect.centery else -1.0
                angle = minimo * lado
            teto = min(ball.max_speed_now, Settings.BALL_HARD_MAX_SPEED)
            speed = min(ball.velocity.length() * ball.accel, teto)

            saida = self.shop_for(side).paddle_speed()
            speed = min(speed * saida, Settings.BALL_HARD_MAX_SPEED)

            vx = 1 if side == "left" else -1
            ball.velocity = (
                Vector2(vx * math.cos(angle), math.sin(angle)) * speed
            )

            if side == "left":
                ball.pos.x = paddle.rect.right + ball.radius
            else:
                ball.pos.x = paddle.rect.left - ball.radius

            ball.last_hit_side = side        # <- credito dos blocos
            self.supers[side].add_hit()
            self.play_sound("paddle")

    def point_to(self, side):
        self.play_sound("goal")
        self.score.add_point(side)
        self.supers[side].add_point()
        self.shop_for(side).add_coins(Settings.COIN_PER_GOAL)
        self.reset_round(direction=-1 if side == "right" else 1)

    def reset_round(self, direction):
        if max(self.score.left, self.score.right) < Settings.WIN_SCORE:
            self.reset_ball_set(direction)
            return

        venceu_jogador = self.score.left > self.score.right
        for ball in self.balls:
            ball.stop()

        if self.mode == "solo" and venceu_jogador:
            self.game.show_victory(
                mode=self.mode,
                difficulty=self.difficulty,
                difficulty_name=self.difficulty_name,
                phase=self.phase,
                left_score=self.score.left,
                right_score=self.score.right,
            )
            return

        vencedor = self.left_label if venceu_jogador else self.right_label
        self.state = "over"
        self.message = (
            f"{vencedor} venceu!  Start jogar de novo  ·  Esc menu"
        )

    def quebrar_horizontal(self, ball):
        """Bola reta nunca obriga a IA a sair do lugar.

        Gira a velocidade em 8 a 20 graus, preservando a velocidade
        total. Sem isso, rebotes no centro devolvem a bola na
        horizontal para sempre e o jogo fica em equilibrio.
        """
        if abs(ball.velocity.y) >= 1.0:
            return
        if abs(ball.velocity.x) < 1.0:
            return

        angulo = random.uniform(8.0, 20.0)
        if random.random() < 0.5:
            angulo = -angulo

        ball.velocity = ball.velocity.rotate(angulo)

    @property
    def ball_ceiling(self):
        return min(
            max(Settings.BALL_MAX_SPEED, self.level.ball_speed * 2.0),
            Settings.BALL_HARD_MAX_SPEED,
        )

    def shop_for(self, side):
        return self.game.shops[side]

    def ball_scale(self):
        """Maior bonus de tamanho entre os lados: a bola e unica."""
        return max(
            self.shop_for("left").bonus(ShopItem.BALL_SIZE),
            self.shop_for("right").bonus(ShopItem.BALL_SIZE),
        )

    def apply_magnet(self, ball, dt):
        """Puxa a bola para o centro da raquete de quem comprou ima."""
        for paddle, side in ((self.left, "left"), (self.right, "right")):
            nivel = self.shop_for(side).magnet_total()
            if nivel <= 0:
                continue

            vindo = (ball.velocity.x < 0 and side == "left") or (
                ball.velocity.x > 0 and side == "right"
            )
            if not vindo:
                continue

            falta = paddle.rect.centery - ball.pos.y
            if abs(falta) < 1.0:
                continue

            velocidade = ball.velocity.length()
            if velocidade < 1.0:
                continue

            empurrao = min(nivel * Settings.MAGNET_PULL * dt, abs(falta))
            nova = Vector2(
                ball.velocity.x,
                ball.velocity.y + math.copysign(empurrao, falta),
            )
            if nova.length_squared() > 1e-9:
                nova.scale_to_length(velocidade)
            ball.velocity = nova

    def draw_coin_hud(self, surface):
        """Moeda com a quantidade, no canto de cada jogador."""
        y = 98

        esquerda = self.shop_for("left")
        x = Settings.PADDLE_MARGIN + 6
        draw_coin(surface, (x, y), raio=8)
        texto = self.font_hud.render(
            format_coins(esquerda.coins), True, Settings.COIN_COLOR
        )
        surface.blit(texto, (x + 14, y - texto.get_height() // 2))

        if self.mode != "versus":
            return

        direita = self.shop_for("right")
        xd = Settings.WIDTH - Settings.PADDLE_MARGIN - 6
        draw_coin(surface, (xd, y), raio=8)
        txt = self.font_hud.render(
            format_coins(direita.coins), True, Settings.COIN_COLOR
        )
        surface.blit(txt, (xd - 14 - txt.get_width(), y - txt.get_height() // 2))

    def make_ball(self, center):
        ball = Ball(
            center,
            speed=self.level.ball_speed,
            max_speed=self.ball_ceiling,
        )
        ball.speed_factor = self.speed_factor

        escala = 1.0 + self.ball_scale()
        if escala > 1.0:
            ball.radius = int(round(Settings.BALL_RADIUS * escala))
        return ball

    def spawn_point(self, direction=1):
        """Centro da quadra, deslocado quando o losango ocupa o meio."""
        centro = Vector2(self.area.center)
        if self.field.diamond > 0:
            folga = max(self.field.diamond, self.field.diamond_radius_y)
            folga += Settings.BALL_RADIUS + 30
            centro.x += -folga if direction >= 0 else folga
        return centro

    def reset_ball_set(self, direction):
        """Limpa e reusa a MESMA lista: a IA guarda essa referencia."""
        self.balls.clear()
        nova = self.make_ball(self.spawn_point(direction))
        nova.reset(direction)
        self.aplicar_angulo_inicial(nova)
        self.balls.append(nova)

    # ---------- desenho ----------
    def draw(self, surface):
        surface.fill(Settings.BG_COLOR)
        self.draw_court(surface)
        self.field.draw(surface)
        self.draw_goal_gates(surface)

        for block in self.blocks:
            block.draw(surface, self.font_block)

        for drop in self.drops:
            drop.draw(surface, self.font_block)

        self.score.draw(surface)
        self.left.draw(surface)
        self.right.draw(surface)

        for ball in self.balls:
            ball.draw(surface)

        self.draw_labels(surface)
        self.draw_super_bars(surface)
        self.draw_coin_hud(surface)
        self.draw_phase(surface)
        self.draw_effect_hud(surface)
        self.draw_overlay(surface)
        self.draw_flash(surface)
        self.draw_banner(surface)
        self.draw_super_banner(surface)

    def draw_court(self, surface):
        x = self.area.centerx
        for y in range(self.area.top + 10, self.area.bottom, 34):
            pygame.draw.rect(surface, Settings.LINE_COLOR, (x - 2, y, 4, 18))

    def draw_goal_gates(self, surface):
        if self.shrink_timer <= 0:
            return

        meio = self.area.centery
        metade = Settings.GOAL_SHRINK_HEIGHT // 2
        topo_gol = meio - metade
        base_gol = meio + metade

        topo_parede = self.area.top + self.field.corner
        base_parede = self.area.bottom - self.field.corner

        for x in (self.area.left, self.area.right - 6):
            if topo_gol > topo_parede:
                pygame.draw.rect(
                    surface,
                    Settings.WALL_COLOR,
                    (x, topo_parede, 6, topo_gol - topo_parede),
                )
            if base_parede > base_gol:
                pygame.draw.rect(
                    surface,
                    Settings.WALL_COLOR,
                    (x, base_gol, 6, base_parede - base_gol),
                )

            pygame.draw.rect(
                surface,
                Settings.GOAL_COLOR,
                (x, topo_gol, 6, base_gol - topo_gol),
                width=2,
            )

    def draw_labels(self, surface):
        esquerda = self.font_small.render(
            self.left_label, True, Settings.DIM_COLOR
        )
        direita = self.font_small.render(
            self.right_label, True, Settings.DIM_COLOR
        )

        surface.blit(esquerda, (Settings.PADDLE_MARGIN, 18))
        surface.blit(
            direita,
            (
                Settings.WIDTH - Settings.PADDLE_MARGIN - direita.get_width(),
                18,
            ),
        )

    def draw_super_bars(self, surface):
        largura, altura = 240, 16
        y = 46

        esquerda = pygame.Rect(Settings.PADDLE_MARGIN, y, largura, altura)
        direita = pygame.Rect(
            Settings.WIDTH - Settings.PADDLE_MARGIN - largura, y, largura, altura
        )

        magnus_ativo = self.magnus_timer > 0
        self.supers["left"].draw_bar(
            surface,
            esquerda,
            active=magnus_ativo and self.magnus_owner == "left",
        )
        self.supers["right"].draw_bar(
            surface,
            direita,
            active=magnus_ativo and self.magnus_owner == "right",
        )

        dica_esq = "E" if self.game.joystick is None else "X"
        dica_dir = "CPU" if self.mode == "solo" else "R.Ctrl"

        texto_esq = self.font_hud.render(
            self.supers["left"].text(dica_esq), True, Settings.DIM_COLOR
        )
        surface.blit(texto_esq, (Settings.PADDLE_MARGIN, y + altura + 4))

        texto_dir = self.font_hud.render(
            self.supers["right"].text(dica_dir), True, Settings.DIM_COLOR
        )
        surface.blit(
            texto_dir,
            (
                Settings.WIDTH - Settings.PADDLE_MARGIN - texto_dir.get_width(),
                y + altura + 4,
            ),
        )

    def draw_phase(self, surface):
        if self.mode != "solo":
            return
        texto = self.font_small.render(
            f"FASE {self.phase}", True, Settings.ACCENT
        )
        surface.blit(texto, texto.get_rect(center=(self.area.centerx, 118)))

    def draw_effect_hud(self, surface):
        avisos = []
        if self.magnus_timer > 0:
            avisos.append(f"MAGNUS {self.magnus_timer:.1f}s")
        if self.speed_factor > 1:
            avisos.append(f"VELOCIDADE x{self.speed_factor:g}")
        if self.shrink_timer > 0:
            avisos.append(f"GOL REDUZIDO {int(self.shrink_timer + 0.99)}s")
        if len(self.balls) > 1:
            avisos.append(f"BOLAS {len(self.balls)}")

        if not avisos:
            return

        cor = (
            Settings.MAGNUS_COLOR
            if self.magnus_timer > 0
            else Settings.ACCENT
        )
        texto = self.font_small.render("   ·   ".join(avisos), True, cor)
        surface.blit(
            texto,
            texto.get_rect(
                center=(self.area.centerx, self.area.bottom - 26)
            ),
        )

    def draw_overlay(self, surface):
        if self.state == "playing":
            return

        texto = self.font_small.render(self.message, True, Settings.ACCENT)
        caixa = texto.get_rect(
            center=(self.area.centerx, self.area.centery + 140)
        )
        painel = caixa.inflate(30, 18)

        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((0, 0, 0, 150))

        surface.blit(fundo, painel.topleft)
        surface.blit(texto, caixa)

    def draw_flash(self, surface):
        if self.flash_timer <= 0:
            return

        alpha = int(210 * (self.flash_timer / Settings.UPGRADE_FLASH_TIME))
        camada = pygame.Surface(self.area.size, pygame.SRCALPHA)
        camada.fill((255, 255, 255, alpha))
        surface.blit(camada, (0, 0))

    def draw_banner(self, surface):
        if self.banner_timer <= 0:
            return

        titulo = self.font_banner.render(
            self.banner_title, True, self.banner_color
        )
        sub = self.font_small.render(
            self.banner_sub, True, Settings.FG_COLOR
        )

        largura = max(titulo.get_width(), sub.get_width()) + 48
        altura = titulo.get_height() + sub.get_height() + 34

        painel = pygame.Rect(0, 0, largura, altura)
        painel.center = (self.area.centerx, 200)

        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((10, 12, 18, 215))
        surface.blit(fundo, painel.topleft)

        pygame.draw.rect(
            surface, self.banner_color, painel, width=2, border_radius=12
        )
        surface.blit(
            titulo, titulo.get_rect(center=(painel.centerx, painel.top + 26))
        )
        surface.blit(
            sub, sub.get_rect(center=(painel.centerx, painel.bottom - 24))
        )

    def draw_super_banner(self, surface):
        if self.super_banner_timer <= 0:
            return

        titulo = self.font_banner.render(
            self.super_banner_title, True, Settings.MAGNUS_COLOR
        )
        sub = self.font_small.render(
            self.super_banner_sub, True, Settings.FG_COLOR
        )

        largura = max(titulo.get_width(), sub.get_width()) + 48
        altura = titulo.get_height() + sub.get_height() + 34

        painel = pygame.Rect(0, 0, largura, altura)
        painel.center = (self.area.centerx, 310)

        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((10, 12, 18, 215))
        surface.blit(fundo, painel.topleft)

        pygame.draw.rect(
            surface, Settings.MAGNUS_COLOR, painel, width=2, border_radius=12
        )
        surface.blit(
            titulo, titulo.get_rect(center=(painel.centerx, painel.top + 26))
        )
        surface.blit(
            sub, sub.get_rect(center=(painel.centerx, painel.bottom - 24))
        )