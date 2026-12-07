"""Loja entre fases: gasta as moedas em melhorias permanentes."""

import pygame

from entities.shop import INFO, ShopItem, draw_coin, format_coins
from scenes.base import Scene
from settings import Settings


class ShopScene(Scene):
    def __init__(self, game, mode, difficulty, difficulty_name,
                 phase, left_score, right_score):
        super().__init__(game)
        self.mode = mode
        self.difficulty = difficulty
        self.difficulty_name = difficulty_name
        self.phase = phase
        self.left_score = left_score
        self.right_score = right_score

        self.shop = game.shops["left"]
        self.items = list(ShopItem)
        self.index = 0
        self.note = ""
        self.note_timer = 0.0

    # ---------- navegacao ----------
    def move(self, passo):
        self.index = (self.index + passo) % len(self.items)

    def say(self, texto):
        self.note = texto
        self.note_timer = 1.6

    def confirm(self):
        item = self.items[self.index]

        if self.shop.is_maxed(item):
            self.say("TETO ATINGIDO")
            return

        preco = self.shop.price(item)
        if not self.shop.can_afford(preco):
            self.say("MOEDAS INSUFICIENTES")
            return

        self.shop.buy(item)
        self.say(f"COMPRADO  -{format_coins(preco)}")

    def back(self):
        self.game.show_victory(
            mode=self.mode,
            difficulty=self.difficulty,
            difficulty_name=self.difficulty_name,
            phase=self.phase,
            left_score=self.left_score,
            right_score=self.right_score,
        )

    # ---------- entrada ----------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.move(-1)
            elif event.key == pygame.K_DOWN:
                self.move(1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.confirm()
            elif event.key == pygame.K_ESCAPE:
                self.back()

        elif event.type == pygame.JOYHATMOTION:
            if event.value[1] > 0:
                self.move(-1)
            elif event.value[1] < 0:
                self.move(1)

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button in (
                Settings.GAMEPAD_CONFIRM_BUTTON,
                Settings.GAMEPAD_START_BUTTON,
            ):
                self.confirm()
            elif event.button == Settings.GAMEPAD_BACK_BUTTON:
                self.back()

    def update(self, dt):
        self.note_timer = max(0.0, self.note_timer - dt)

    # ---------- desenho ----------
    def draw(self, surface):
        surface.fill(Settings.BG_COLOR)

        titulo = self.game.font_title.render("LOJA", True, Settings.COIN_COLOR)
        surface.blit(titulo, titulo.get_rect(center=(Settings.WIDTH // 2, 74)))

        draw_coin(surface, (Settings.WIDTH // 2 - 34, 126), raio=11)
        moedas = self.game.font_option.render(
            format_coins(self.shop.coins), True, Settings.COIN_COLOR
        )
        surface.blit(moedas, moedas.get_rect(midleft=(Settings.WIDTH // 2 - 16, 126)))

        topo = 172
        for i, item in enumerate(self.items):
            self.draw_row(surface, item, topo + i * 78, i == self.index)

        self.draw_footer(surface)
        self.draw_note(surface)

    def draw_row(self, surface, item, y, selecionado):
        caixa = pygame.Rect(0, 0, 620, 66)
        caixa.center = (Settings.WIDTH // 2, y)

        fundo = Settings.SHOP_ROW if selecionado else Settings.SHOP_PANEL
        pygame.draw.rect(surface, fundo, caixa, border_radius=10)
        borda = Settings.COIN_COLOR if selecionado else Settings.LINE_COLOR
        pygame.draw.rect(surface, borda, caixa, width=2, border_radius=10)

        info = INFO[item]

        titulo = self.game.font_option.render(info["titulo"], True, Settings.FG_COLOR)
        surface.blit(titulo, (caixa.left + 18, caixa.top + 10))

        teto = info["teto"]() if callable(info["teto"]) else info["teto"]
        detalhe = self.game.font_small.render(
            f"{info['texto']}  -  {teto}", True, Settings.DIM_COLOR
        )
        detalhe = self.game.font_small.render(
            f"{info['texto']}  -  {info['teto']}", True, Settings.DIM_COLOR
        )
        surface.blit(detalhe, (caixa.left + 18, caixa.top + 40))

        if self.shop.is_maxed(item):
            preco_txt = "TETO"
            cor = Settings.SHOP_LOCK
        else:
            preco = self.shop.price(item)
            preco_txt = format_coins(preco)
            cor = (
                Settings.COIN_COLOR
                if self.shop.can_afford(preco)
                else Settings.SHOP_LOCK
            )

        texto_preco = self.game.font_option.render(preco_txt, True, cor)
        surface.blit(
            texto_preco,
            texto_preco.get_rect(midright=(caixa.right - 18, caixa.top + 22)),
        )

        nivel = self.game.font_small.render(
            f"nivel {self.shop.label(item)}", True, Settings.MAGNET_COLOR
        )
        surface.blit(
            nivel, nivel.get_rect(midright=(caixa.right - 18, caixa.top + 46))
        )

    def draw_footer(self, surface):
        if self.game.joystick is not None:
            dica = "Direcional escolhe · Start compra · Back volta"
        else:
            dica = "↑ ↓ escolher    Enter comprar    Esc voltar"

        texto = self.game.font_small.render(dica, True, Settings.DIM_COLOR)
        surface.blit(
            texto,
            texto.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 26)),
        )

    def draw_note(self, surface):
        if self.note_timer <= 0:
            return

        texto = self.game.font_option.render(self.note, True, Settings.ACCENT)
        caixa = texto.get_rect(center=(Settings.WIDTH // 2, 508))

        painel = caixa.inflate(40, 20)
        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((0, 0, 0, 190))

        surface.blit(fundo, painel.topleft)
        surface.blit(texto, caixa)