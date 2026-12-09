"""Loja entre fases: melhorias com juros e modelos de raquete."""

import pygame

from entities.shop import (
    INFO,
    MODEL_INFO,
    PaddleModel,
    ShopItem,
    draw_coin,
    format_coins,
    teto_texto,
)
from scenes.base import Scene
from settings import Settings

TAB_ITENS = 1
TAB_MODELOS = 2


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
        self.tab = TAB_ITENS
        self.index = 0
        self.note = ""
        self.note_timer = 0.0

    # ---------- listas ----------
    def rows(self):
        if self.tab == TAB_ITENS:
            return list(ShopItem)
        return list(PaddleModel)

    def row_count(self):
        return len(self.rows())

    # ---------- navegacao ----------
    def move(self, passo):
        total = self.row_count()
        if total:
            self.index = (self.index + passo) % total

    def switch_tab(self, passo):
        self.tab = TAB_MODELOS if self.tab == TAB_ITENS else TAB_ITENS
        self.index = 0
        self.game.audio.play("ui")

    def say(self, texto):
        self.note = texto
        self.note_timer = 1.6

    # ---------- acoes ----------
    def confirm(self):
        if self.tab == TAB_ITENS:
            self.confirm_item()
        else:
            self.confirm_model()

    def confirm_item(self):
        item = self.rows()[self.index]

        if self.shop.is_maxed(item):
            self.say("TETO ATINGIDO")
            return

        preco = self.shop.price(item)
        if not self.shop.can_afford(preco):
            self.say("MOEDAS INSUFICIENTES")
            return

        self.shop.buy(item)
        self.game.save_progress()
        self.game.audio.play("coin")
        self.say(f"COMPRADO  -{format_coins(preco)}")

    def confirm_model(self):
        modelo = self.rows()[self.index]

        # ja tem o modelo: so equipa, sem cobrar de novo
        if self.shop.owns(modelo):
            if self.shop.model == modelo:
                self.say("JA ESTA EQUIPADA")
                return
            self.shop.equip(modelo)
            self.game.save_progress()
            self.game.audio.play("ui")
            self.say(f"EQUIPADA  {MODEL_INFO[modelo]['nome']}")
            return

        preco = MODEL_INFO[modelo]["preco"]
        if not self.shop.can_afford(preco):
            self.say(f"FALTAM {format_coins(preco - self.shop.coins)} MOEDAS")
            return

        resultado = self.shop.buy_model(modelo)
        if resultado != "ok":
            self.say("NÃO DISPONIVEL")
            return

        self.game.save_progress()
        self.game.audio.play("coin")
        self.say(f"EQUIPADO  -{format_coins(preco)}")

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
                self.game.audio.play("ui")
            elif event.key == pygame.K_DOWN:
                self.move(1)
                self.game.audio.play("ui")
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.switch_tab(event.key)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.confirm()
            elif event.key == pygame.K_ESCAPE:
                self.back()

        elif event.type == pygame.JOYHATMOTION:
            if event.value[1] > 0:
                self.move(-1)
            elif event.value[1] < 0:
                self.move(1)
            elif event.value[0] != 0:
                self.switch_tab(event.value[0])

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
        surface.blit(titulo, titulo.get_rect(center=(Settings.WIDTH // 2, 62)))

        draw_coin(surface, (Settings.WIDTH // 2 - 34, 112), raio=11)
        moedas = self.game.font_option.render(
            format_coins(self.shop.coins), True, Settings.COIN_COLOR
        )
        surface.blit(moedas, moedas.get_rect(midleft=(Settings.WIDTH // 2 - 16, 112)))

        self.draw_tabs(surface)

        linhas = self.rows()
        topo = 196
        for i, linha in enumerate(linhas):
            y = topo + i * 74
            selecionado = i == self.index
            if self.tab == TAB_ITENS:
                self.draw_item(surface, linha, y, selecionado)
            else:
                self.draw_model(surface, linha, y, selecionado)

        self.draw_footer(surface)
        self.draw_note(surface)

    def draw_tabs(self, surface):
        for tab, rotulo in ((TAB_ITENS, "MELHORIAS"), (TAB_MODELOS, "RAQUETES")):
            ativo = tab == self.tab
            cor = Settings.COIN_COLOR if ativo else Settings.DIM_COLOR
            texto = self.game.font_option.render(rotulo, True, cor)
            centro = (Settings.WIDTH // 2 + (-110 if tab == TAB_ITENS else 110), 154)
            caixa = texto.get_rect(center=centro)
            surface.blit(texto, caixa)
            if ativo:
                pygame.draw.line(
                    surface, Settings.COIN_COLOR,
                    (caixa.left, caixa.bottom + 3), (caixa.right, caixa.bottom + 3), 2,
                )

    def _base_box(self, surface, y, selecionado):
        caixa = pygame.Rect(0, 0, 620, 62)
        caixa.center = (Settings.WIDTH // 2, y)
        fundo = Settings.SHOP_ROW if selecionado else Settings.SHOP_PANEL
        pygame.draw.rect(surface, fundo, caixa, border_radius=10)
        borda = Settings.COIN_COLOR if selecionado else Settings.LINE_COLOR
        pygame.draw.rect(surface, borda, caixa, width=2, border_radius=10)
        return caixa

    def draw_item(self, surface, item, y, selecionado):
        caixa = self._base_box(surface, y, selecionado)
        info = INFO[item]

        titulo = self.game.font_option.render(info["titulo"], True, Settings.FG_COLOR)
        surface.blit(titulo, (caixa.left + 18, caixa.top + 8))

        detalhe = self.game.font_small.render(
            f"{info['texto']}  -  {teto_texto(item)}", True, Settings.DIM_COLOR
        )
        surface.blit(detalhe, (caixa.left + 18, caixa.top + 36))

        if self.shop.is_maxed(item):
            preco_txt, cor = "TETO", Settings.SHOP_LOCK
        else:
            preco = self.shop.price(item)
            preco_txt = format_coins(preco)
            cor = (
                Settings.COIN_COLOR
                if self.shop.can_afford(preco)
                else Settings.SHOP_LOCK
            )

        texto = self.game.font_option.render(preco_txt, True, cor)
        surface.blit(texto, texto.get_rect(midright=(caixa.right - 18, caixa.top + 20)))

        nivel = self.game.font_small.render(
            f"nivel {self.shop.label(item)}", True, Settings.MAGNET_COLOR
        )
        surface.blit(nivel, nivel.get_rect(midright=(caixa.right - 18, caixa.top + 44)))

    def draw_model(self, surface, modelo, y, selecionado):
        caixa = self._base_box(surface, y, selecionado)
        info = MODEL_INFO[modelo]

        cor = info["cor"] or self.game.paddle_color_rgb()
        amostra = pygame.Rect(0, 0, 14, 26)
        amostra.midleft = (caixa.left + 18, caixa.centery)
        pygame.draw.rect(surface, cor, amostra, border_radius=4)
        pygame.draw.rect(surface, Settings.LINE_COLOR, amostra, width=1, border_radius=4)

        titulo = self.game.font_option.render(info["nome"], True, cor)
        surface.blit(titulo, (amostra.right + 12, caixa.top + 8))

        detalhe = self.game.font_small.render(info["texto"], True, Settings.DIM_COLOR)
        surface.blit(detalhe, (amostra.right + 12, caixa.top + 36))

        equipada = self.shop.model == modelo
        tem = self.shop.owns(modelo)

        if equipada:
            rotulo, cor_rotulo = "EQUIPADA", Settings.MAGNET_COLOR
        elif tem:
            rotulo, cor_rotulo = "USAR", Settings.COIN_COLOR
        else:
            preco = info["preco"]
            rotulo = format_coins(preco)
            cor_rotulo = (
                Settings.COIN_COLOR
                if self.shop.can_afford(preco)
                else Settings.SHOP_LOCK
            )

        texto = self.game.font_option.render(rotulo, True, cor_rotulo)
        surface.blit(texto, texto.get_rect(midright=(caixa.right - 18, caixa.centery)))

    def draw_footer(self, surface):
        if self.game.joystick is not None:
            dica = "Cima/baixo escolhe · Esq/dir troca de aba · Start compra · Back volta"
        else:
            dica = "↑ ↓ escolher    ← → aba    Enter comprar    Esc voltar"

        texto = self.game.font_small.render(dica, True, Settings.DIM_COLOR)
        surface.blit(
            texto,
            texto.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 26)),
        )

    def draw_note(self, surface):
        if self.note_timer <= 0:
            return

        texto = self.game.font_option.render(self.note, True, Settings.ACCENT)
        caixa = texto.get_rect(center=(Settings.WIDTH // 2, 540))

        painel = caixa.inflate(40, 20)
        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((0, 0, 0, 190))

        surface.blit(fundo, painel.topleft)
        surface.blit(texto, caixa)