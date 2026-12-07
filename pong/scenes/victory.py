"""Tela de vitoria: resultado da fase, continuar e loja."""

import pygame

from levels import level_config
from scenes.base import Scene
from settings import Settings
from entities.shop import draw_coin, format_coins

class VictoryScene(Scene):
    SHOP_TIME = 2.5

    def __init__(
        self,
        game,
        mode,
        difficulty,
        difficulty_name,
        phase,
        left_score,
        right_score,
    ):
        super().__init__(game)
        self.mode = mode
        self.difficulty = difficulty or Settings.DIFFICULTIES[1][1]
        self.difficulty_name = difficulty_name or Settings.DIFFICULTIES[1][0]
        self.phase = phase
        self.left_score = left_score
        self.right_score = right_score

        self.index = 0
        self.note = ""
        self.note_timer = 0.0

        self.current_level = level_config(
            phase, self.difficulty["speed"], self.difficulty["reaction"]
        )
        self.next_level = level_config(
            phase + 1, self.difficulty["speed"], self.difficulty["reaction"]
        )

    # ---------- opcoes ----------
    def options(self):
        return (
            (f"Continuar · fase {self.next_level.number}", "continue"),
            ("Loja", "shop"),
        )

    def move(self, passo):
        self.index = (self.index + passo) % len(self.options())

    def confirm(self):
        acao = self.options()[self.index][1]

        if acao == "continue":
            self.game.start_match(
                mode=self.mode,
                difficulty=self.difficulty,
                difficulty_name=self.difficulty_name,
                phase=self.next_level.number,
            )
        else:
            self.game.open_shop(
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
                self.game.to_menu()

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
                self.game.to_menu()

    def update(self, dt):
        self.note_timer = max(0.0, self.note_timer - dt)

    # ---------- desenho ----------
    def draw(self, surface):
        surface.fill(Settings.BG_COLOR)

        titulo = self.game.font_title.render("VOCÊ GANHOU!", True, Settings.BALL_COLOR)
        surface.blit(titulo, titulo.get_rect(center=(Settings.WIDTH // 2, 118)))

        placar = f"Fase {self.phase} · {self.left_score} x {self.right_score}"
        
        draw_coin(surface, (Settings.WIDTH // 2 - 40, 210), raio=9)
        moedas = self.game.font_small.render(
            format_coins(self.game.shops["left"].coins),
            True,
            Settings.COIN_COLOR,
        )
        surface.blit(moedas, moedas.get_rect(midleft=(Settings.WIDTH // 2 - 24, 210)))
        sub = self.game.font_option.render(placar, True, Settings.FG_COLOR)
        surface.blit(sub, sub.get_rect(center=(Settings.WIDTH // 2, 184)))

        self.draw_preview(surface)
        self.draw_options(surface)
        self.draw_footer(surface)
        self.draw_note(surface)

    def draw_preview(self, surface):
        legenda = self.game.font_small.render(
            f"Próxima: fase {self.next_level.number}", True, Settings.ACCENT
        )
        surface.blit(legenda, legenda.get_rect(center=(Settings.WIDTH // 2, 240)))

        losango = (
            "—"
            if self.next_level.diamond == 0
            else f"{self.next_level.diamond} px"
        )

        linhas = (
            "Adversário "
            f"{self.current_level.ai_speed:.0f} → {self.next_level.ai_speed:.0f} px/s",
            f"Quinas nas laterais: {self.next_level.corner} px",
            f"Bola {self.current_level.ball_speed:.0f} → "
            f"{self.next_level.ball_speed:.0f} px/s",
            f"Losango central: {losango}",
        )

        for i, linha in enumerate(linhas):
            texto = self.game.font_small.render(linha, True, Settings.DIM_COLOR)
            surface.blit(
                texto,
                texto.get_rect(center=(Settings.WIDTH // 2, 274 + i * 24)),
            )

    def draw_options(self, surface):
        topo = 406
        for i, (label, _acao) in enumerate(self.options()):
            selecionado = i == self.index
            cor = Settings.FG_COLOR if selecionado else Settings.DIM_COLOR

            texto = self.game.font_option.render(label, True, cor)
            caixa = texto.get_rect(center=(Settings.WIDTH // 2, topo + i * 62))

            if selecionado:
                barra = caixa.inflate(56, 24)
                pygame.draw.rect(surface, Settings.PANEL_COLOR, barra, border_radius=10)
                pygame.draw.rect(
                    surface, Settings.ACCENT, barra, width=2, border_radius=10
                )

            surface.blit(texto, caixa)

    def draw_footer(self, surface):
        if self.game.joystick is not None:
            dica = "Direcional escolhe · Start confirma · Back menu"
        else:
            dica = "↑ ↓ escolher    Enter confirmar    Esc menu"

        texto = self.game.font_small.render(dica, True, Settings.DIM_COLOR)
        surface.blit(
            texto,
            texto.get_rect(center=(Settings.WIDTH // 2, Settings.HEIGHT - 26)),
        )

    def draw_note(self, surface):
        if self.note_timer <= 0:
            return

        texto = self.game.font_option.render(self.note, True, Settings.GOAL_COLOR)
        caixa = texto.get_rect(center=(Settings.WIDTH // 2, 528))

        painel = caixa.inflate(40, 20)
        fundo = pygame.Surface(painel.size, pygame.SRCALPHA)
        fundo.fill((0, 0, 0, 190))

        surface.blit(fundo, painel.topleft)
        surface.blit(texto, caixa)