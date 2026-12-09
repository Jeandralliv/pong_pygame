"""Opcoes: resolucao, janela ou tela cheia, volume e cor da raquete."""

import pygame

from scenes.base import Scene
from settings import Settings

LINHA_RESOLUCAO = 0
LINHA_MODO = 1
LINHA_VOLUME = 2
LINHA_COR = 3
TOTAL_LINHAS = 4

ROTULOS = ("RESOLUÇÃO", "MODO", "VOLUME", "COR DA RAQUETE")


class OptionsScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.index = LINHA_RESOLUCAO
        self.note = ""
        self.note_timer = 0.0

    def say(self, texto):
        self.note = texto
        self.note_timer = 1.4

    def move(self, passo):
        self.index = (self.index + passo) % TOTAL_LINHAS
        self.game.audio.play("ui")

    def change(self, passo):
        if self.index == LINHA_RESOLUCAO:
            if self.game.fullscreen:
                self.game.toggle_fullscreen()
            self.game.cycle_resolution(passo)
            self.say(self.game.resolution_label())
        elif self.index == LINHA_MODO:
            self.game.toggle_fullscreen()
            self.say("TELA CHEIA" if self.game.fullscreen else "JANELA")
        elif self.index == LINHA_VOLUME:
            atual = self.game.config.get("volume", 0.7)
            novo = round(atual + passo * Settings.AUDIO_VOLUME_STEP, 2)
            self.game.set_volume(max(0.0, min(1.0, novo)))
            self.game.save_config_now()
            self.game.audio.play("ui")
            self.say(f"VOLUME {self.game.volume_cells()}/"
                    f"{Settings.AUDIO_VOLUME_BAR_CELLS}")
        elif self.index == LINHA_COR:
            self.game.cycle_paddle_color(passo)
            self.game.audio.play("ui")
            self.say(self.game.paddle_color_label())

    def back(self):
        self.game.save_config_now()
        from scenes.menu import MenuScene

        self.game.scene = MenuScene(self.game)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.move(-1)
            elif event.key == pygame.K_DOWN:
                self.move(1)
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.change(-1 if event.key == pygame.K_LEFT else 1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.index == LINHA_MODO:
                    self.change(1)
                elif self.index == LINHA_RESOLUCAO:
                    self.change(1)
                else:
                    self.change(1)
            elif event.key == pygame.K_ESCAPE:
                self.back()

        elif event.type == pygame.JOYHATMOTION:
            if event.value[1] > 0:
                self.move(-1)
            elif event.value[1] < 0:
                self.move(1)
            elif event.value[0] != 0:
                self.change(1 if event.value[0] > 0 else -1)

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button in (
                Settings.GAMEPAD_CONFIRM_BUTTON,
                Settings.GAMEPAD_START_BUTTON,
            ):
                self.change(1)
            elif event.button == Settings.GAMEPAD_BACK_BUTTON:
                self.back()

    def update(self, dt):
        self.note_timer = max(0.0, self.note_timer - dt)

    def draw(self, surface):
        surface.fill(Settings.BG_COLOR)

        titulo = self.game.font_title.render("OPÇÕES", True, Settings.ACCENT)
        surface.blit(titulo, titulo.get_rect(center=(Settings.WIDTH // 2, 88)))

        topo = 190
        for i, rotulo in enumerate(ROTULOS):
            self.draw_row(surface, i, rotulo, topo + i * 82)

        dica = self.game.font_small.render(
            "↑ ↓ escolher    ← → mudar    Esc voltar", True, Settings.DIM_COLOR
        )
        surface.blit(
            dica,
            dica.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 40)),
        )

        if self.note_timer > 0:
            texto = self.game.font_small.render(self.note, True, Settings.ACCENT)
            surface.blit(
                texto,
                texto.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 72)),
            )

    def draw_row(self, surface, indice, rotulo, y):
        selecionado = indice == self.index
        caixa = pygame.Rect(0, 0, 560, 66)
        caixa.center = (Settings.WIDTH // 2, y)

        fundo = Settings.SHOP_ROW if selecionado else Settings.SHOP_PANEL
        pygame.draw.rect(surface, fundo, caixa, border_radius=10)
        borda = Settings.ACCENT if selecionado else Settings.LINE_COLOR
        pygame.draw.rect(surface, borda, caixa, width=2, border_radius=10)

        nome = self.game.font_option.render(rotulo, True, Settings.FG_COLOR)
        surface.blit(nome, (caixa.left + 20, caixa.centery - nome.get_height() // 2))

        if indice == LINHA_VOLUME:
            self.draw_volume(surface, caixa)
        elif indice == LINHA_COR:
            self.draw_color(surface, caixa)
        else:
            valor = self.game.resolution_label()
            texto = self.game.font_option.render(valor, True, Settings.ACCENT)
            surface.blit(
                texto,
                texto.get_rect(midright=(caixa.right - 20, caixa.centery)),
            )

    def draw_volume(self, surface, caixa):
        passos = Settings.AUDIO_VOLUME_BAR_CELLS
        cheios = self.game.volume_cells()
        largura = 16
        vao = 4
        total = passos * (largura + vao) - vao
        x = caixa.right - 20 - total
        y = caixa.centery - 9

        for i in range(passos):
            cor = Settings.ACCENT if i < cheios else Settings.SHOP_LOCK
            pygame.draw.rect(
                surface, cor,
                pygame.Rect(x + i * (largura + vao), y, largura, 18),
                border_radius=3,
            )

    def draw_color(self, surface, caixa):
        amostra = pygame.Rect(0, 0, 26, 26)
        amostra.midright = (caixa.right - 20, caixa.centery)
        pygame.draw.rect(
            surface, self.game.paddle_color_rgb(), amostra, border_radius=5
        )
        pygame.draw.rect(
            surface, Settings.LINE_COLOR, amostra, width=1, border_radius=5
        )

        nome = self.game.font_option.render(
            self.game.paddle_color_label(), True, Settings.ACCENT
        )
        surface.blit(
            nome, nome.get_rect(midright=(amostra.left - 14, caixa.centery))
        )