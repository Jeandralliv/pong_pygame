"""debug.py — varredura em camadas. Rode dentro da pasta pong:

    python debug.py
"""
import os
import random
import sys
import traceback
import py_compile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

random.seed(0)          # falha reproduzivel

FALHAS = []
CAMADA = "?"


def camada(nome):
    global CAMADA
    CAMADA = nome
    print("\n" + "=" * 60)
    print(nome)
    print("=" * 60)


def ok(msg):
    print(f"  ok     {msg}")


def falha(msg, exc=None):
    print(f"  FALHA  {msg}")
    FALHAS.append((CAMADA, msg))
    if exc is not None:
        traceback.print_exception(
            type(exc), exc, exc.__traceback__, limit=3
        )


# ------------------------------------------------------------ [1] sintaxe
camada("[1] Sintaxe")
IGNORAR = {".venv", "venv", ".git", "__pycache__", "build", "dist"}
for raiz, pastas, arquivos in os.walk("."):
    pastas[:] = [p for p in pastas if p not in IGNORAR]
    for nome in sorted(arquivos):
        if not nome.endswith(".py"):
            continue
        caminho = os.path.join(raiz, nome)
        try:
            py_compile.compile(caminho, doraise=True)
            ok(caminho)
        except py_compile.PyCompileError as exc:
            falha(caminho, exc)

if FALHAS:
    print("\nCorrija a sintaxe antes de seguir.")
    sys.exit(1)

# ------------------------------------------------------------ [2] imports
camada("[2] Imports")
config_mod = None
save_mod = None
try:
    import config as config_mod
    if hasattr(config_mod, "CONFIG_NAME"):
        config_mod.CONFIG_NAME = "_debug_config.json"

    import savegame as save_mod
    if hasattr(save_mod, "SAVE_NAME"):
        save_mod.SAVE_NAME = "_debug_savegame.json"

    print("  ok     save e config isolados")
except Exception as exc:
    print(f"  aviso  sem isolamento: {exc}")
    print("         seus arquivos reais podem ser gravados")

MODULOS = [
    "settings", "levels", "config", "audio", "savegame", "entities",
    "entities.ball", "entities.paddle", "entities.block",
    "entities.field", "entities.scoreboard", "entities.supermeter",
    "entities.upgrade", "entities.shop", "scenes", "scenes.base",
    "scenes.menu", "scenes.match", "scenes.victory", "scenes.shop",
    "scenes.options", "game", "main",
]
for modulo in MODULOS:
    try:
        __import__(modulo)
        ok(modulo)
    except Exception as exc:
        falha(modulo, exc)

if FALHAS:
    print("\nCorrija os imports antes de seguir.")
    sys.exit(1)

# --------------------------------------------------------- [3] instancias
camada("[3] Instancias")
import pygame
from settings import Settings
from entities.ball import Ball
from entities.block import Block
from entities.field import Field
from entities.paddle import AIPaddle, HumanPaddle, Paddle
from entities.scoreboard import Scoreboard
from entities.shop import Shop
from entities.supermeter import SuperMeter
from entities.upgrade import UpgradeDrop, UpgradeType

pygame.init()
area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)

CASOS = [
    ("Ball", lambda: Ball((480, 300), speed=400)),
    ("Paddle", lambda: Paddle(100, 300)),
    ("HumanPaddle",
     lambda: HumanPaddle(100, 300, pygame.K_w, pygame.K_s)),
    ("AIPaddle",
     lambda: AIPaddle(860, 300, [Ball((480, 300))],
                      speed=400, reaction=0.8)),
    ("Block", lambda: Block(480, 300, 2)),
    ("Field", lambda: Field(area, corner=60, diamond=50)),
    ("Scoreboard", lambda: Scoreboard(pygame.font.Font(None, 76))),
    ("SuperMeter", lambda: SuperMeter("left")),
    ("UpgradeDrop",
     lambda: UpgradeDrop((480, 300), UpgradeType.SPLIT)),
    ("Shop", lambda: Shop("left")),
]

for nome, criar in CASOS:
    try:
        criar()
        ok(nome)
    except Exception as exc:
        falha(nome, exc)

# ------------------------------------------------- [4] invariantes no loop
camada("[4] Partida headless (600 quadros)")
achados = set()


def registra(chave, detalhe):
    if chave in achados:
        return
    achados.add(chave)
    print(f"  FALHA  {chave}: {detalhe}")
    FALHAS.append((CAMADA, chave))


try:
    from game import Game

    game = Game()
    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo",
        difficulty=base,
        difficulty_name="Medio",
        phase=1,
    )
    cena = game.scene
    cena.press_start()
    ok(f"{type(cena).__name__} iniciada com "
       f"{type(cena.right).__name__} na direita")

    margem = cena.area.inflate(80, 80)
    for quadro in range(600):
        cena.update(1 / Settings.FPS)
        cena.draw(game.screen)

        for bola in cena.balls:
            v = bola.velocity.length()
            if v != v or v > Settings.BALL_HARD_MAX_SPEED + 1:
                registra("velocidade invalida", f"quadro {quadro}: {v:.1f}")
            if not margem.collidepoint(bola.pos):
                registra(
                    "bola fora da area",
                    f"quadro {quadro}: "
                    f"({bola.pos.x:.0f}, {bola.pos.y:.0f})",
                )

        for raquete in (cena.left, cena.right):
            if not margem.contains(raquete.rect):
                registra("raquete fora", f"quadro {quadro}: {raquete.rect}")

        if not cena.balls:
            registra("lista de bolas vazia", f"quadro {quadro}")

        if cena.score.left < 0 or cena.score.right < 0:
            registra("placar negativo", f"quadro {quadro}")

    ok("600 quadros sem excecao")
    if not achados:
        ok("nenhuma invariante violada")
except Exception as exc:
    falha("partida", exc)

# ------------------------------------------------------------- limpeza
for nome in (
    "_debug_config.json",
    "_debug_savegame.json",
    "_debug_config.json.tmp",
    "_debug_savegame.json.tmp",
):
    if os.path.isfile(nome):
        try:
            os.remove(nome)
        except OSError:
            pass

if config_mod is not None and hasattr(config_mod, "CONFIG_NAME"):
    config_mod.CONFIG_NAME = "config.json"
if save_mod is not None and hasattr(save_mod, "SAVE_NAME"):
    save_mod.SAVE_NAME = "savegame.json"

# ------------------------------------------------------------- relatorio
print("\n" + "=" * 60)
if FALHAS:
    print(f"{len(FALHAS)} falha(s):")
    for onde, msg in FALHAS:
        print(f"  [{onde}] {msg}")
    sys.exit(1)

print("Nenhuma falha encontrada.")