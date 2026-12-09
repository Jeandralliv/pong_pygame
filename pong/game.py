"""Game: inicializa o Pygame, guarda recursos e troca de telas."""

import sys

import pygame
from audio import Audio
from config import load_config, save_config
from entities.shop import PaddleModel
from scenes.match import MatchScene
from scenes.menu import MenuScene
from scenes.victory import VictoryScene
from settings import Settings
from entities.shop import Shop
from scenes.shop import ShopScene
from savegame import delete_save, load_game, save_game

class Game:
    def __init__(self):
        pygame.init()
        pygame.joystick.init()
        pygame.display.set_caption("Pong — POO com Pygame")

        self.config = load_config()
        self.audio = Audio(self.config.get("volume", 0.7))

        self.screen = pygame.Surface((Settings.WIDTH, Settings.HEIGHT))
        self.window = None
        self._buffer = None
        self.fullscreen = bool(self.config.get("fullscreen", False))
        self.resolution_index = 0

        opcoes = self.resolution_options()
        alvo = tuple(self.config.get("resolution", (0, 0)))
        if alvo in opcoes:
            self.resolution_index = opcoes.index(alvo)

        self.apply_display()
        self.config = load_config()
        self.audio = Audio(self.config.get("volume", 0.7))

        self.window = None
        self._buffer = None
        self.fullscreen = bool(self.config.get("fullscreen", False))
        self.resolution_index = 0

        opcoes = self.resolution_options()
        alvo = tuple(self.config.get("resolution", (0, 0)))
        if alvo in opcoes:
            self.resolution_index = opcoes.index(alvo)

        # aqui a janela e criada: fullscreen ou janelada
        self.apply_display()

        # o mundo do jogo tem tamanho FIXO e nunca vem do display
        self.screen = pygame.Surface((Settings.WIDTH, Settings.HEIGHT)).convert()
        self.area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)
        self.clock = pygame.time.Clock()


        nomes = "segoeuisymbol,arial,dejavusans,liberationsans,freesans"
        self.font_title = pygame.font.SysFont(nomes, 96)
        self.font_option = pygame.font.SysFont(nomes, 38)
        self.font_big = pygame.font.SysFont(nomes, 76)
        self.font_small = pygame.font.SysFont(nomes, 26)

        self.joystick = self.find_gamepad()
        self.scene = MenuScene(self)
        self.shops = {"left": Shop("left"), "right": Shop("right")}
        self.save_loaded = load_game(self.shops)

        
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

    # ---------- janela ----------
    def resolution_options(self):
        """Presets em multiplos da resolucao logica, sem distorcao de proporcao."""
        escalas = getattr(Settings, "RESOLUTION_SCALES", (1.0, 1.25, 1.5, 2.0))
        try:
            desktop = pygame.display.get_desktop_sizes()[0]
        except Exception:
            desktop = (Settings.WIDTH, Settings.HEIGHT)

        opcoes = []
        for fator in escalas:
            largura = int(round(Settings.WIDTH * fator))
            altura = int(round(Settings.HEIGHT * fator))
            if largura <= desktop[0] and altura <= desktop[1]:
                if (largura, altura) not in opcoes:
                    opcoes.append((largura, altura))

        base = (Settings.WIDTH, Settings.HEIGHT)
        if base not in opcoes:
            opcoes.insert(0, base)
        return opcoes

    def resolution_label(self):
        if self.fullscreen:
            return "TELA CHEIA"
        largura, altura = self.resolution_options()[self.resolution_index]
        return f"{largura} x {altura}"

    def apply_display(self):
        opcoes = self.resolution_options()
        self.resolution_index = max(
            0, min(self.resolution_index, len(opcoes) - 1)
        )

        if self.fullscreen:
            tamanho = pygame.display.get_desktop_sizes()[0]
            self.window = pygame.display.set_mode(tamanho, pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(
                opcoes[self.resolution_index], pygame.RESIZABLE
            )

        pygame.display.set_caption("Pong")
        self._buffer = None

        # self.screen NAO muda de tamanho: e o mundo do jogo
        self.config["fullscreen"] = self.fullscreen
        self.config["resolution"] = list(opcoes[self.resolution_index])
        self.save_config_now()

    def cycle_resolution(self, passo):
        opcoes = self.resolution_options()
        if len(opcoes) < 2:
            return
        self.resolution_index = (self.resolution_index + passo) % len(opcoes)
        self.fullscreen = False
        self.apply_display()

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.apply_display()

    def present(self):
        if self.window is None:
            return

        largura, altura = self.window.get_size()
        escala = min(largura / Settings.WIDTH, altura / Settings.HEIGHT)
        alvo = (
            max(1, int(round(Settings.WIDTH * escala))),
            max(1, int(round(Settings.HEIGHT * escala))),
        )

        if self._buffer is None or self._buffer.get_size() != alvo:
            self._buffer = pygame.Surface(alvo).convert()

        if alvo == (Settings.WIDTH, Settings.HEIGHT):
            self._buffer.blit(self.screen, (0, 0))
        else:
            pygame.transform.smoothscale(self.screen, alvo, self._buffer)

        self.window.fill((0, 0, 0))
        self.window.blit(
            self._buffer,
            ((largura - alvo[0]) // 2, (altura - alvo[1]) // 2),
        )
        pygame.display.flip()

    def on_resize(self):
        self._buffer = None

    # ---------- som ----------
    def set_volume(self, valor):
        valor = max(0.0, min(1.0, float(valor)))
        self.config["volume"] = valor
        self.audio.set_volume(valor)

    def volume_cells(self):
        passos = Settings.AUDIO_VOLUME_BAR_CELLS
        return int(round(self.config.get("volume", 0.7) * passos))

    # ---------- cor da raquete ----------
    def palette(self):
        return getattr(Settings, "PADDLE_PALETTE", ())

    def paddle_color_key(self):
        return self.config.get("paddle_color", "classic")

    def paddle_color_rgb(self):
        chave = self.paddle_color_key()
        for nome, _rotulo, rgb in self.palette():
            if nome == chave:
                return rgb
        return self.palette()[0][2] if self.palette() else (240, 240, 240)

    def paddle_color_label(self):
        chave = self.paddle_color_key()
        for nome, rotulo, _rgb in self.palette():
            if nome == chave:
                return rotulo
        return "BRANCA"

    def cycle_paddle_color(self, passo):
        paleta = self.palette()
        if not paleta:
            return
        chaves = [nome for nome, _rotulo, _rgb in paleta]
        atual = self.paddle_color_key()
        indice = chaves.index(atual) if atual in chaves else 0
        indice = (indice + passo) % len(chaves)
        self.config["paddle_color"] = chaves[indice]
        self.save_config_now()

    # ---------- modelos ----------
    def save_progress(self):
        return save_game(self.shops)

    def reset_progress(self):
        for shop in self.shops.values():
            shop.reset()
        self.save_loaded = False
        return delete_save()


    # ---------- persistencia das preferencias ----------
    def save_config_now(self):
        return save_config(self.config)

    # ---------- cenas ----------
    def open_options(self):
        from scenes.options import OptionsScene

        self.scene = OptionsScene(self)

    # ---------- troca de telas ----------
    def start_match(
        self,
        mode="solo",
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
        self.running = True
        relogio = pygame.time.Clock()

        while self.running:
            dt = min(relogio.tick(Settings.FPS) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.on_resize()
                else:
                    self.scene.handle_event(event)

            if not self.running:
                break
            
            self.scene.update(dt)
            self.scene.draw(self.screen)
            self.present()