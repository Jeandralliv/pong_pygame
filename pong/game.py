"""Game: inicializa o Pygame, guarda recursos e troca de telas."""

import sys

import pygame

from scenes.match import MatchScene
from scenes.menu import MenuScene
from scenes.victory import VictoryScene
from settings import Settings
from entities.shop import Shop
from scenes.shop import ShopScene

class Game:
    def __init__(self):
        pygame.init()
        pygame.joystick.init()
        pygame.display.set_caption("Pong — POO com Pygame")

        self.screen = pygame.display.set_mode((Settings.WIDTH, Settings.HEIGHT))
        self.area = self.screen.get_rect()
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.Font(None, 96)
        self.font_option = pygame.font.Font(None, 38)
        self.font_big = pygame.font.Font(None, 76)
        self.font_small = pygame.font.Font(None, 26)

        self.joystick = self.find_gamepad()
        self.scene = MenuScene(self)
        self.shops = {"left": Shop("left"), "right": Shop("right")}

    def shop_for(self, side):
        return self.shops[side]

    def add_coins(self, side, amount):
        self.shops[side].add_coins(amount)

    def open_shop(self, mode, difficulty, difficulty_name, phase,
                left_score, right_score):
        self.scene = ShopScene(
            self,
            mode=mode,
            difficulty=difficulty,
            difficulty_name=difficulty_name,
            phase=phase,
            left_score=left_score,
            right_score=right_score,
        )

    def find_gamepad(self):
        """Pega o primeiro controle com pelo menos dois eixos."""
        for i in range(pygame.joystick.get_count()):
            pad = pygame.joystick.Joystick(i)
            pad.init()
            if pad.get_numaxes() >= 2:
                return pad
        return None

    # ---------- troca de telas ----------
    def start_match(
        self,
        mode="versus",
        difficulty=None,
        difficulty_name="",
        phase=1,
    ):
        self.scene = MatchScene(
        self,
        mode=mode,
        difficulty=difficulty,
        difficulty_name=difficulty_name,
        phase=phase,
        )

    def show_victory(
        self,
        mode,
        difficulty,
        difficulty_name,
        phase,
        left_score,
        right_score,
    ):
        self.scene = VictoryScene(
            self,
            mode=mode,
            difficulty=difficulty,
            difficulty_name=difficulty_name,
            phase=phase,
            left_score=left_score,
            right_score=right_score,
        )
    def to_menu(self):
        self.scene = MenuScene(self)

    def quit(self):
        pygame.quit()
        sys.exit(0)

    # ---------- ciclo principal ----------
    def run(self):
        while True:
            dt = self.clock.tick(Settings.FPS) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit()
                self.scene.handle_event(event)

            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()