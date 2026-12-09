"""Tela inicial: escolha do modo e da dificuldade."""

import pygame

from scenes.base import Scene
from settings import Settings


class MenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.step = "mode"          # mode | difficulty
        self.index = 0

    # ---------- opções da etapa atual ----------
    def options(self):
        if self.step == "mode":
            return [
                ("1 jogador — contra o computador", "solo"),
                ("2 jogadores — gamepad vs teclado", "versus"),
                ("OPÇÕES", "options"),
            ]
        return [(nome, (nome, cfg)) for nome, cfg in Settings.DIFFICULTIES]

    def move(self, passo):
        total = len(self.options())
        self.index = (self.index + passo) % total

    def confirm(self):
        if self.step == "mode":
            escolha = self.options()[self.index][1]
            if escolha == "solo":
                self.step = "difficulty"
                self.index = 0
            elif escolha == "options":
                self.game.open_options()
            elif escolha == "versus":
                self.game.start_match(mode="versus")
            return

        nome, cfg = self.options()[self.index][1]
        self.game.start_match(mode="solo", difficulty=cfg, difficulty_name=nome)

    def back(self):
        if self.step == "difficulty":
            self.step = "mode"
            self.index = 0
        else:
            self.game.quit()

    # ---------- entrada: teclado e controle ----------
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

    # ---------- desenho ----------
    def draw(self, surface):
        surface.fill(Settings.BG_COLOR)

        titulo = self.game.font_title.render("PONG", True, Settings.FG_COLOR)
        surface.blit(titulo, titulo.get_rect(center=(Settings.WIDTH // 2, 130)))

        linha_y = 176
        pygame.draw.rect(
            surface,
            Settings.ACCENT,
            (Settings.WIDTH // 2 - 60, linha_y, 120, 3),
            border_radius=2,
        )

        legenda = "Escolha o modo de jogo"
        if self.step == "difficulty":
            legenda = "Dificuldade do computador"
        sub = self.game.font_small.render(legenda, True, Settings.ACCENT)
        surface.blit(sub, sub.get_rect(center=(Settings.WIDTH // 2, 212)))

        self._draw_options(surface)
        self._draw_footer(surface)

    def _draw_options(self, surface):
        top = 300
        for i, (label, _payload) in enumerate(self.options()):
            selecionado = i == self.index
            cor = Settings.FG_COLOR if selecionado else Settings.DIM_COLOR

            texto = self.game.font_option.render(label, True, cor)
            caixa = texto.get_rect(center=(Settings.WIDTH // 2, top + i * 68))

            if selecionado:
                barra = caixa.inflate(56, 24)
                pygame.draw.rect(
                    surface, Settings.PANEL_COLOR, barra, border_radius=10
                )
                pygame.draw.rect(
                    surface, Settings.ACCENT, barra, width=2, border_radius=10
                )

            surface.blit(texto, caixa)

    def _draw_footer(self, surface):
        if self.step == "difficulty":
            dica = "↑ ↓ escolher    Start para começar    Esc voltar"
        else:
            dica = "↑ ↓ escolher    Start para confirmar    Esc sair"

        texto = self.game.font_small.render(dica, True, Settings.DIM_COLOR)
        surface.blit(texto, texto.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 45)))

        if self.game.joystick is None:
            aviso = "Gamepad não encontrado — jogador 1 usa W/S no teclado"
            cor = Settings.BALL_COLOR
            t = self.game.font_small.render(aviso, True, cor)
            surface.blit(
                t, t.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 85))
            )