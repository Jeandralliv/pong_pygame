"""Checagem completa do projeto Pong antes de rodar.

Coloque em pong/check.py e rode de dentro da pasta pong:

    python check.py

Nao abre janela e nao toca nos seus arquivos reais: usa save e config
de teste, apagados no fim. Codigo de saida 0 = tudo certo, 1 = problema.
"""

import os
import sys
import py_compile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

FALHAS = []
AVISOS = []
IGNORAR = {
    ".venv", "venv", ".git", "__pycache__",
    "build", "dist", ".idea", ".vscode",
}


def ok(msg):
    print(f"  ok     {msg}")


def falhou(msg):
    print(f"  FALHA  {msg}")
    FALHAS.append(msg)


def aviso(msg):
    print(f"  aviso  {msg}")
    AVISOS.append(msg)


def conferir(condicao, descricao):
    if condicao:
        ok(descricao)
    else:
        falhou(descricao)


def etapa(titulo):
    print(f"\n{titulo}")


# =====================================================================
# [0] Pasta do projeto
# =====================================================================
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

etapa("[0] Pasta do projeto")
print(f"  check.py = {BASE}")

if not os.path.isfile("settings.py"):
    print("\n  settings.py nao esta aqui. Mova o check.py para a pasta")
    print("  que contem settings.py, game.py e main.py, e rode de novo.")
    sys.exit(1)


# =====================================================================
# [1] Sintaxe
# =====================================================================
etapa("[1] Sintaxe dos arquivos .py")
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
            ultima = str(exc.msg).strip().splitlines()[-1]
            falhou(f"{caminho} -> {ultima}")

if FALHAS:
    print("\nCorrija a sintaxe antes de continuar.")
    sys.exit(1)


# =====================================================================
# [1b] pygame
# =====================================================================
etapa("[1b] pygame")
try:
    import pygame

    ok(f"pygame {pygame.version.ver}")
except Exception as exc:
    falhou(f"pygame -> {type(exc).__name__}: {exc}")
    print("\nInstale o pygame: pip install pygame")
    sys.exit(1)


# =====================================================================
# [1c] Isolamento de save e config
# =====================================================================
etapa("[1c] Isolando save e config")
SAVE_TESTE = "_check_savegame.json"
CONFIG_TESTE = "_check_config.json"

try:
    import config as config_mod
    import savegame as save_mod
except Exception as exc:
    falhou(f"import de savegame/config -> {type(exc).__name__}: {exc}")
    print("\nSem esses modulos o check nao roda. Confira se os arquivos")
    print("savegame.py e config.py existem na pasta do projeto.")
    sys.exit(1)

if not hasattr(config_mod, "config_path") or not hasattr(config_mod, "CONFIG_NAME"):
    falhou("config.py sem CONFIG_NAME ou config_path()")
    print("\nSem esses dois o check sobrescreveria seu config.json real.")
    sys.exit(1)

save_mod.SAVE_NAME = SAVE_TESTE
config_mod.CONFIG_NAME = CONFIG_TESTE

for nome in (SAVE_TESTE, CONFIG_TESTE, SAVE_TESTE + ".tmp", CONFIG_TESTE + ".tmp"):
    if os.path.isfile(nome):
        os.remove(nome)

ok(f"save de teste   -> {os.path.basename(save_mod.save_path())}")
ok(f"config de teste -> {os.path.basename(config_mod.config_path())}")
ok("seus arquivos reais nao serao tocados")


# =====================================================================
# [2] Imports
# =====================================================================
etapa("[2] Imports")
MODULOS = [
    "settings",
    "levels",
    "entities.ball",
    "entities.block",
    "entities.field",
    "entities.paddle",
    "entities.scoreboard",
    "entities.supermeter",
    "entities.upgrade",
    "entities.shop",
    "entities",
    "scenes.base",
    "scenes.menu",
    "scenes.match",
    "scenes.victory",
    "scenes.shop",
    "scenes.options",
    "scenes",
    "config",
    "audio",
    "savegame",
    "game",
    "main",
]

for modulo in MODULOS:
    try:
        __import__(modulo)
        ok(modulo)
    except Exception as exc:
        falhou(f"{modulo} -> {type(exc).__name__}: {exc}")

if FALHAS:
    print("\nCorrija os imports antes de continuar.")
    sys.exit(1)


# =====================================================================
# [3] Constantes
# =====================================================================
etapa("[3] Constantes do Settings")
from settings import Settings

NECESSARIAS = [
    "WIDTH", "HEIGHT", "FPS", "BG_COLOR", "FG_COLOR", "DIM_COLOR",
    "LINE_COLOR", "ACCENT", "BALL_COLOR", "PANEL_COLOR", "WALL_COLOR",
    "GOAL_COLOR", "CORNER_COLOR", "CORNER_EDGE", "DIAMOND_COLOR",
    "DIAMOND_EDGE",
    "PADDLE_W", "PADDLE_H", "PADDLE_MARGIN", "PADDLE_SPEED",
    "BALL_RADIUS", "BALL_SPEED", "BALL_MAX_SPEED", "BALL_HARD_MAX_SPEED",
    "BALL_ACCEL", "BALL_MAX_COUNT", "MAX_BOUNCE_ANGLE",
    "BLOCK_W", "BLOCK_H", "BLOCK_MIN_DURABILITY", "BLOCK_MAX_DURABILITY",
    "BLOCK_SPAWN_INTERVAL", "BLOCK_SPAWN_MIN", "BLOCK_SPAWN_MAX",
    "BLOCK_FIELD_MARGIN", "BLOCK_COLORS",
    "UPGRADE_DURATION", "UPGRADE_BANNER_TIME", "UPGRADE_FLASH_TIME",
    "UPGRADE_SPEED_MULTIPLIER", "UPGRADE_PICKUP_DELAY", "GOAL_SHRINK_HEIGHT",
    "LEVEL_AI_SPEED_STEP", "LEVEL_AI_REACTION_STEP", "LEVEL_AI_SPEED_MAX",
    "LEVEL_AI_REACTION_MAX", "LEVEL_CORNER_STEP", "LEVEL_CORNER_MAX",
    "LEVEL_BALL_SPEED_STEP", "LEVEL_BALL_SPEED_MAX",
    "LEVEL_DIAMOND_START_PHASE", "LEVEL_DIAMOND_BASE", "LEVEL_DIAMOND_STEP",
    "LEVEL_DIAMOND_MAX", "LEVEL_DIAMOND_RATIO", "MID_CORNER_SCALE",
    "WIN_SCORE",
    "GAMEPAD_AXIS", "GAMEPAD_DEADZONE", "GAMEPAD_CONFIRM_BUTTON",
    "GAMEPAD_BACK_BUTTON", "GAMEPAD_START_BUTTON", "DIFFICULTIES",
    "SUPER_START_CAPACITY", "SUPER_CAPACITY_STEP", "SUPER_CAPACITY_MAX",
    "SUPER_GAIN_PER_HIT", "SUPER_GAIN_PER_POINT",
    "SUPER_GAIN_BLOCK_HIT", "SUPER_GAIN_BLOCK_DESTROYED", "SUPER_GAIN_UPGRADE",
    "MAGNUS_DURATION", "MAGNUS_STRENGTH", "MAGNUS_COLOR",
    "SUPER_COLOR", "SUPER_READY_COLOR", "SUPER_BANNER_TIME",
    "SUPER_GAMEPAD_BUTTON", "AI_SUPER_DELAY",
    "COIN_PER_GOAL", "COIN_PER_BLOCK", "SHOP_BASE_PRICE", "SHOP_PRICE_GROWTH",
    "SHOP_PADDLE_SIZE_STEP", "SHOP_PADDLE_SIZE_MAX",
    "SHOP_MAGNET_STEP", "SHOP_MAGNET_MAX",
    "SHOP_BALL_SIZE_STEP", "SHOP_BALL_SIZE_MAX",
    "SHOP_BALL_SPEED_STEP", "SHOP_BALL_SPEED_MAX",
    "MAGNET_PULL", "MAGNET_COLOR",
    "COIN_COLOR", "COIN_EDGE", "SHOP_PANEL", "SHOP_ROW", "SHOP_LOCK",
]

for nome in NECESSARIAS:
    if hasattr(Settings, nome):
        ok(nome)
    else:
        falhou(f"Settings.{nome} nao existe")


# =====================================================================
# [3b] Coerencia
# =====================================================================
etapa("[3b] Coerencia dos valores")
if FALHAS:
    print("  (coerencia pulada: falta constante)")
else:
    conferir(
        Settings.BLOCK_MIN_DURABILITY <= Settings.BLOCK_MAX_DURABILITY,
        "durabilidade minima <= maxima",
    )
    conferir(
        not [
            d for d in range(
                Settings.BLOCK_MIN_DURABILITY,
                Settings.BLOCK_MAX_DURABILITY + 1,
            )
            if d not in Settings.BLOCK_COLORS
        ],
        f"BLOCK_COLORS cobre 1..{Settings.BLOCK_MAX_DURABILITY}",
    )
    conferir(
        all(
            "speed" in cfg and "reaction" in cfg
            for _nome, cfg in Settings.DIFFICULTIES
        ),
        "DIFFICULTIES com speed e reaction",
    )
    conferir(
        Settings.BALL_MAX_SPEED < Settings.BALL_HARD_MAX_SPEED,
        "teto de quique menor que o teto absoluto",
    )
    conferir(
        Settings.SUPER_CAPACITY_MAX >= Settings.SUPER_START_CAPACITY,
        "capacidade do super coerente",
    )
    conferir(Settings.MAGNUS_STRENGTH > 0, "MAGNUS_STRENGTH positivo")
    conferir(
        Settings.COIN_PER_GOAL > 0 and Settings.COIN_PER_BLOCK > 0,
        "moedas por gol e por bloco positivas",
    )
    conferir(
        Settings.SHOP_PRICE_GROWTH > 1.0,
        f"juros compostos acima de 1 ({Settings.SHOP_PRICE_GROWTH:g})",
    )

    passo = Settings.SHOP_MAGNET_STEP
    teto = Settings.SHOP_MAGNET_MAX
    compras_ate_teto = int(round(teto / passo)) if passo > 0 else 0
    conferir(
        passo > 0
        and abs(passo * compras_ate_teto - teto) < 1e-9
        and 1 <= compras_ate_teto <= 40,
        f"ima chega ao teto em {compras_ate_teto} compras",
    )
    conferir(
        Settings.MAGNET_PULL > 0,
        f"ima utilizavel (forca {Settings.MAGNET_PULL:g})",
    )


# =====================================================================
# [3c] Constantes das funcoes novas
# =====================================================================
etapa("[3c] Constantes das funcoes novas")
NOVAS = {
    "RESOLUTION_SCALES": "(1.0, 1.25, 1.5, 1.75, 2.0)",
    "AUDIO_VOLUME_DEFAULT": "0.7",
    "AUDIO_VOLUME_STEP": "0.1",
    "AUDIO_VOLUME_BAR_CELLS": "10",
    "MODEL_HEIGHT_MIN": "0.6",
    "MODEL_HEIGHT_SAFETY": "2.0",
    "MODEL_MAGNET_SAFETY": "3.0",
    "PADDLE_PALETTE": "tuplas (chave, ROTULO, (r, g, b))",
}

faltando_novas = []
for nome, exemplo in NOVAS.items():
    if hasattr(Settings, nome):
        ok(nome)
    else:
        falhou(f"Settings.{nome} nao existe")
        faltando_novas.append((nome, exemplo))

if faltando_novas:
    print("\n  Acrescente ao settings.py:")
    for nome, exemplo in faltando_novas:
        print(f"    {nome} = {exemplo}")


# =====================================================================
# [4] Metodos de classe
# =====================================================================
etapa("[4] Metodos das classes")
from entities.ball import Ball
from entities.block import Block
from entities.field import Field
from entities.paddle import AIPaddle, GamepadPaddle, HumanPaddle, Paddle
from entities.scoreboard import Scoreboard
from entities.shop import Shop, ShopItem
from entities.supermeter import SuperMeter
from entities.upgrade import UpgradeDrop, UpgradeType
from scenes.match import MatchScene
from scenes.menu import MenuScene
from scenes.options import OptionsScene
from scenes.shop import ShopScene
from scenes.victory import VictoryScene

ESPERADO = {
    Ball: (
        "reset", "stop", "clone", "scale_speed", "integrate",
        "bounce_walls", "update", "draw", "rect", "max_speed_now",
    ),
    Paddle: (
        "reset", "move", "update", "draw", "set_height_scale",
        "set_color", "_apply", "_clamp",
    ),
    HumanPaddle: ("update",),
    GamepadPaddle: ("update",),
    AIPaddle: ("update", "_target_y"),
    Block: ("hit", "draw", "color"),
    Field: (
        "set_corner", "set_diamond", "solids", "obstacle_rects",
        "resolve_ball", "draw", "diamond_radius_y", "max_diamond",
        "max_corner",
    ),
    Scoreboard: ("reset", "add_point", "draw"),
    SuperMeter: (
        "add", "add_hit", "add_point", "consume", "reset",
        "draw_bar", "text", "ready", "ratio",
    ),
    UpgradeDrop: ("update", "draw", "collectible"),
    Shop: (
        "add_coins", "can_afford", "price", "is_maxed", "buy",
        "bonus", "label", "reset",
        "owns", "model_bonus", "model_price", "buy_model", "equip",
        "paddle_color", "height_scale", "paddle_speed", "magnet_total",
    ),
    MenuScene: ("handle_event", "update", "draw", "confirm", "move", "back"),
    OptionsScene: ("handle_event", "update", "draw", "move", "change", "back"),
    MatchScene: (
        "handle_event", "update", "draw", "press_start", "begin",
        "restart", "make_ball", "reset_ball_set", "spawn_point",
        "aplicar_angulo_inicial",
        "apply_upgrade", "show_banner", "point_to", "reset_round",
        "try_activate_super", "apply_magnus", "apply_magnet",
        "update_ai_super", "show_super_banner", "add_super",
        "hit_blocks", "collect_drops", "hit_paddles", "find_block_spot",
        "spawn_blocks", "reflect_off_rect", "update_balls",
        "draw_super_bars", "draw_super_banner", "draw_coin_hud",
        "shop_for", "ball_scale", "ball_ceiling",
        "apply_shop_bonuses", "play_sound", "mudou_direcao",
    ),
    VictoryScene: (
        "handle_event", "update", "draw", "draw_preview",
        "draw_options", "draw_footer", "draw_note", "confirm",
        "move", "options",
    ),
    ShopScene: (
        "handle_event", "update", "draw", "move", "confirm", "back",
        "switch_tab", "rows", "confirm_item", "confirm_model",
    ),
}

for classe, nomes in ESPERADO.items():
    for nome in nomes:
        if hasattr(classe, nome):
            ok(f"{classe.__name__}.{nome}")
        else:
            falhou(f"{classe.__name__} sem '{nome}'")


# =====================================================================
# [4b] Atributos de instancia
# =====================================================================
etapa("[4b] Atributos de instancia")
try:
    bola_teste = Ball((0, 0))
    for nome in ("last_hit_side", "speed_factor", "base_speed", "radius"):
        conferir(hasattr(bola_teste, nome), f"Ball tem {nome} na instancia")

    raquete_teste = Paddle(100, 100)
    for nome in ("color", "height_scale", "spawn", "speed", "rect", "_y"):
        conferir(
            hasattr(raquete_teste, nome),
            f"Paddle tem {nome} na instancia",
        )
    conferir(
        isinstance(getattr(raquete_teste, "_y", None), float),
        "Paddle._y e float (acumulador de fracao)",
    )

    loja_teste = Shop("left")
    for nome in ("coins", "levels", "purchases", "side", "models", "model"):
        conferir(hasattr(loja_teste, nome), f"Shop tem {nome} na instancia")
    conferir(
        loja_teste.coins == 0 and len(loja_teste.levels) == len(ShopItem),
        "Shop nasce zerada com os 4 itens",
    )
except Exception as exc:
    falhou(f"atributos de instancia -> {type(exc).__name__}: {exc}")


# =====================================================================
# [5] Simulacao de partida
# =====================================================================
etapa("[5] Simulacao de partida (sem janela)")
game = None
try:
    from game import Game

    game = Game()
    ok("Game criada")

    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    scene = game.scene

    if not isinstance(scene, MatchScene):
        falhou(f"start_match devolveu {type(scene).__name__}")
        scene = None
    else:
        ok("MatchScene criada")
        scene.press_start()
        ok(f"press_start -> state={scene.state}")

        if hasattr(scene.right, "balls"):
            conferir(
                scene.right.balls is scene.balls,
                "IA compartilha a lista de bolas da cena",
            )
            id_antes = id(scene.balls)
            scene.point_to("left")
            conferir(
                id(scene.balls) == id_antes,
                "lista de bolas preservada apos um ponto",
            )
        else:
            falhou("raquete direita sem atributo 'balls'")

        for _ in range(240):
            scene.update(1 / Settings.FPS)
            scene.draw(game.screen)
        ok("240 frames de partida sem excecao")

        scene.spawn_blocks()
        for _ in range(120):
            scene.update(1 / Settings.FPS)
            scene.draw(game.screen)
        ok(f"blocos na tela: {len(scene.blocks)}")

        for tipo in UpgradeType:
            scene.apply_upgrade(tipo, scene.balls[0])
            ok(f"upgrade {tipo.name}")

        for _ in range(180):
            scene.update(1 / Settings.FPS)
            scene.draw(game.screen)
        ok("180 frames com upgrades sem excecao")
except Exception as exc:
    falhou(f"simulacao -> {type(exc).__name__}: {exc}")
    game = None


# =====================================================================
# [5b] Geometria da quadra e movimento da IA
# =====================================================================
etapa("[5b] Geometria da quadra e movimento da IA")
try:
    from pygame.math import Vector2

    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    cena = game.scene
    cena.press_start()

    conferir(
        tuple(cena.area.size) == (Settings.WIDTH, Settings.HEIGHT),
        f"area da partida = {tuple(cena.area.size)} "
        f"(esperado {(Settings.WIDTH, Settings.HEIGHT)})",
    )
    conferir(
        cena.right.rect.right <= cena.area.right,
        f"raquete direita dentro da quadra "
        f"(right={cena.right.rect.right}, area.right={cena.area.right})",
    )
    conferir(
        cena.left.rect.left >= cena.area.left,
        f"raquete esquerda dentro da quadra (left={cena.left.rect.left})",
    )

    bola = cena.balls[0]
    conferir(
        abs(bola.velocity.y) > 1.0,
        f"bola sai em diagonal (vy={bola.velocity.y:.1f})",
    )

    ia = cena.right
    conferir(ia.speed > 0, f"IA com speed = {ia.speed:g}")

    bola.pos.update(cena.area.centerx, ia.rect.centery - 180)
    bola.velocity = Vector2(300, 0)
    y_antes = ia.rect.centery
    for _ in range(60):
        cena.update(1 / Settings.FPS)

    conferir(
        ia.rect.centery != y_antes,
        f"IA se moveu em 1 s ({y_antes} -> {ia.rect.centery})",
    )
    conferir(ia.rect.centery < y_antes, "IA subiu na direcao da bola")

    # rebote de centro: a bola precisa IR na direcao da raquete
    for nome, paddle, x, vx in (
        ("right", cena.right, cena.right.rect.left - 2, 300.0),
        ("left", cena.left, cena.left.rect.right + 2, -300.0),
    ):
        bola.pos.update(x, paddle.rect.centery)
        retangulo = getattr(bola, "rect", None)
        if retangulo is not None:
            retangulo.center = (int(x), int(paddle.rect.centery))

        bola.velocity = Vector2(vx, 0)
        cena.hit_paddles(bola)

        conferir(
            abs(bola.velocity.y) > 1.0,
            f"rebote de centro em {nome} gera angulo "
            f"(vy={bola.velocity.y:.1f})",
        )
except Exception as exc:
    falhou(f"geometria e IA -> {type(exc).__name__}: {exc}")


# =====================================================================
# [5c] Acumulador de fracao no Paddle.move
# =====================================================================
etapa("[5c] Acumulador de fracao no Paddle.move")
try:
    area_teste = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)
    p = Paddle(100, area_teste.centery)
    antes = p.rect.centery
    for _ in range(20):
        p.move(-0.05, 1 / Settings.FPS, area_teste)
    conferir(
        p.rect.centery < antes,
        f"passos de 0,05 px acumulam ({antes} -> {p.rect.centery})",
    )

    p2 = Paddle(100, area_teste.top + 5)
    for _ in range(200):
        p2.move(-1.0, 1 / Settings.FPS, area_teste)
    conferir(
        p2.rect.top >= area_teste.top,
        f"raquete nao sai pelo topo (top={p2.rect.top})",
    )
    conferir(
        p2.rect.bottom <= area_teste.bottom,
        "raquete nao sai por baixo",
    )
except Exception as exc:
    falhou(f"acumulador -> {type(exc).__name__}: {exc}")


# =====================================================================
# [6] Super e Magnus
# =====================================================================
etapa("[6] Barra de super e efeito Magnus")
try:
    meter = SuperMeter("left")
    conferir(
        meter.capacity == Settings.SUPER_START_CAPACITY,
        f"capacidade inicial = {Settings.SUPER_START_CAPACITY}",
    )
    meter.add(Settings.SUPER_START_CAPACITY - 1)
    conferir(not meter.ready, "um ponto antes de encher: nao pronta")
    meter.add_hit()
    conferir(meter.ready, "ultima rebatida enche a barra")

    cap_antes = meter.capacity
    conferir(meter.consume() is True, "consume() aceita quando pronta")
    conferir(meter.charge == 0, "carga zerada apos consumo")
    conferir(
        meter.capacity == cap_antes + Settings.SUPER_CAPACITY_STEP,
        f"exigencia sobe {Settings.SUPER_CAPACITY_STEP}",
    )
    conferir(meter.consume() is False, "consume() recusa com barra vazia")

    for _ in range(20):
        meter.charge = meter.capacity
        meter.consume()
    conferir(
        meter.capacity <= Settings.SUPER_CAPACITY_MAX,
        f"exigencia respeita o teto de {Settings.SUPER_CAPACITY_MAX}",
    )
except Exception as exc:
    falhou(f"SuperMeter -> {type(exc).__name__}: {exc}")


try:
    from pygame.math import Vector2

    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    scene = game.scene
    scene.press_start()

    scene.supers["left"].charge = scene.supers["left"].capacity
    conferir(scene.try_activate_super("left") is True, "jogador ativa o super")
    conferir(scene.magnus_timer > 0, "magnus entrou em vigor")
    conferir(scene.magnus_owner == "left", "dono do magnus registrado")

    bola = scene.balls[0]
    bola.pos.update(scene.area.center)
    bola.velocity = Vector2(300, 0)
    antes = bola.velocity.length()
    for _ in range(30):
        scene.apply_magnus(bola, 1 / 60)
    conferir(
        abs(antes - bola.velocity.length()) < 1.0,
        "magnus nao altera a velocidade",
    )
    conferir(
        abs(bola.velocity.y) > 10,
        f"magnus curvou a bola (vy = {bola.velocity.y:.0f})",
    )

    scene.supers["right"].charge = scene.supers["right"].capacity
    for _ in range(int(Settings.AI_SUPER_DELAY * Settings.FPS) + 30):
        scene.update(1 / Settings.FPS)
    conferir(
        scene.magnus_owner == "right"
        or scene.supers["right"].charge < scene.supers["right"].capacity,
        "CPU ativou o super sozinha",
    )
except Exception as exc:
    falhou(f"super na partida -> {type(exc).__name__}: {exc}")


# =====================================================================
# [6b] Fontes de super
# =====================================================================
etapa("[6b] Fontes de super")
try:
    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    scene = game.scene
    scene.press_start()

    meter = scene.supers["left"]
    meter.charge = 0
    meter.capacity = Settings.SUPER_START_CAPACITY

    bola = scene.balls[0]
    bola.last_hit_side = "left"

    antes = meter.charge
    meter.add_hit()
    conferir(
        meter.charge - antes == Settings.SUPER_GAIN_PER_HIT,
        f"rebatida rende +{Settings.SUPER_GAIN_PER_HIT}",
    )

    antes = meter.charge
    meter.add_point()
    conferir(
        meter.charge - antes == Settings.SUPER_GAIN_PER_POINT,
        f"ponto rende +{Settings.SUPER_GAIN_PER_POINT}",
    )

    if not scene.blocks:
        scene.spawn_blocks()

    if scene.blocks:
        meter.charge = 0
        bloco = scene.blocks[0]
        bloco.durability = 1
        bola.last_hit_side = "left"
        bola.pos.update(bloco.rect.left - 1, bloco.rect.centery)
        scene.hit_blocks(bola)
        esperado = (
            Settings.SUPER_GAIN_BLOCK_HIT + Settings.SUPER_GAIN_BLOCK_DESTROYED
        )
        conferir(
            meter.charge == esperado,
            f"bloco destruido rendeu +{meter.charge:.0f} "
            f"(esperado {esperado:.0f})",
        )
    else:
        aviso("sem blocos para testar o ganho de super")

    meter.charge = 0
    solta = UpgradeDrop(bola.rect.center, UpgradeType.SPLIT, delay=0)
    scene.drops.append(solta)
    bola.pos.update(solta.rect.center)
    scene.collect_drops(bola)
    conferir(
        meter.charge >= Settings.SUPER_GAIN_UPGRADE,
        f"upgrade coletado rendeu +{meter.charge:.0f}",
    )
except Exception as exc:
    falhou(f"fontes de super -> {type(exc).__name__}: {exc}")


# =====================================================================
# [7] Vitoria, loja e progressao
# =====================================================================
etapa("[7] Vitoria, loja e progressao")
try:
    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    cena1 = game.scene
    cena1.press_start()

    fase1 = cena1.phase
    cpu1 = cena1.level.ai_speed
    quina1 = cena1.level.corner
    losango1 = cena1.level.diamond
    bola1 = cena1.level.ball_speed

    for _ in range(Settings.WIN_SCORE):
        if not isinstance(game.scene, MatchScene):
            break
        game.scene.point_to("left")

    if not isinstance(game.scene, VictoryScene):
        falhou(f"vitoria abriu {type(game.scene).__name__}")
    else:
        ok("vitoria abriu VictoryScene")
        game.scene.draw(game.screen)
        ok("VictoryScene desenhou sem excecao")

        acoes = [acao for _rotulo, acao in game.scene.options()]
        conferir("shop" in acoes, "vitoria oferece a opcao Loja")
        conferir("continue" in acoes, "vitoria oferece a opcao Continuar")

        if "continue" in acoes:
            game.scene.index = acoes.index("continue")
            game.scene.confirm()

        if not isinstance(game.scene, MatchScene):
            falhou(f"continuar abriu {type(game.scene).__name__}")
        else:
            cena2 = game.scene
            ok(f"continuar abriu MatchScene na fase {cena2.phase}")
            conferir(cena2.phase == fase1 + 1, "fase avancou 1")
            conferir(cena2.level.ai_speed > cpu1, "CPU mais rapida")
            conferir(cena2.level.corner > quina1, "quinas maiores")
            conferir(cena2.level.diamond >= losango1, "losango nao regride")
            conferir(cena2.level.ball_speed > bola1, "bola mais rapida")
            conferir(cena2.state == "ready", "nova partida em estado ready")
except Exception as exc:
    falhou(f"fluxo de vitoria -> {type(exc).__name__}: {exc}")


# =====================================================================
# [8] Quadra: quinas, entalhes e losango
# =====================================================================
etapa("[8] Quadra: quinas, entalhes e losango")
try:
    from pygame.math import Vector2

    area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)

    campo_reto = Field(area, corner=0, diamond=0)
    conferir(len(campo_reto.solids()) == 0, "fase 1: quadra sem solidos")

    campo = Field(area, corner=60, diamond=50)
    conferir(
        len(campo.solids()) == 7,
        f"7 solidos na quadra: {len(campo.solids())}",
    )
    conferir(
        len(campo.obstacle_rects(16)) == 7,
        "obstacle_rects devolve 7 caixas",
    )

    bola_quina = Ball((0, 0), speed=300)
    bola_quina.pos.update(area.left + 30, area.top + 30)
    bola_quina.velocity = Vector2(-400, -400)
    antes_vx = bola_quina.velocity.x
    campo.resolve_ball(bola_quina)
    conferir(bola_quina.velocity.x > antes_vx, "quina reflete a bola")

    estreia = Settings.LEVEL_DIAMOND_START_PHASE
    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=estreia
    )
    cena = game.scene
    cena.press_start()
    conferir(
        cena.field.diamond > 0,
        f"fase {estreia}: losango ativo ({cena.field.diamond} px)",
    )

    fora = True
    for ball in cena.balls:
        for caixa in cena.field.obstacle_rects(0):
            if caixa.collidepoint(ball.pos):
                fora = False
    conferir(fora, "bolas nascem fora dos solidos")
except Exception as exc:
    falhou(f"quadra -> {type(exc).__name__}: {exc}")


# =====================================================================
# [9] Progressao de fases (informativo)
# =====================================================================
etapa("[9] Progressao de fases (base Medio)")
from levels import level_config

base = Settings.DIFFICULTIES[1][1]
print("   fase   cpu px/s   quina px   losango px   bola px/s")
for fase in (1, 2, 3, 4, 5, 6, 8, 12, 20):
    cfg = level_config(fase, base["speed"], base["reaction"])
    print(
        f"   {cfg.number:>4}   {cfg.ai_speed:>8.0f}   {cfg.corner:>8}   "
        f"{cfg.diamond:>10}   {cfg.ball_speed:>9.0f}"
    )


# =====================================================================
# [10] Dinheiro e loja
# =====================================================================
etapa("[10] Dinheiro e loja")
try:
    loja = Shop("left")
    conferir(
        loja.price(ShopItem.PADDLE_SIZE) == Settings.SHOP_BASE_PRICE,
        f"primeiro preco = {Settings.SHOP_BASE_PRICE:g}",
    )
    conferir(
        loja.buy(ShopItem.PADDLE_SIZE) == "sem moedas",
        "sem moeda nao compra",
    )

    loja.add_coins(1000)
    conferir(loja.buy(ShopItem.PADDLE_SIZE) == "ok", "compra aceita")
    conferir(
        abs(
            loja.price(ShopItem.PADDLE_SIZE)
            - Settings.SHOP_BASE_PRICE * Settings.SHOP_PRICE_GROWTH
        )
        < 0.01,
        f"preco sobe 20%: {loja.price(ShopItem.PADDLE_SIZE):.2f}",
    )
    conferir(
        abs(loja.bonus(ShopItem.PADDLE_SIZE) - Settings.SHOP_PADDLE_SIZE_STEP)
        < 1e-9,
        "bonus de altura aplicado",
    )

    for _ in range(40):
        loja.buy(ShopItem.PADDLE_SIZE)
        loja.add_coins(10000)
    conferir(
        abs(loja.bonus(ShopItem.PADDLE_SIZE) - Settings.SHOP_PADDLE_SIZE_MAX)
        < 1e-9,
        f"teto de raquete = {loja.bonus(ShopItem.PADDLE_SIZE):g}",
    )
    conferir(
        loja.buy(ShopItem.PADDLE_SIZE) == "teto", "compra barrada no teto"
    )

    base = Settings.DIFFICULTIES[1][1]
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    cena = game.scene
    cena.press_start()

    antes = game.shops["left"].coins
    cena.point_to("left")
    conferir(
        abs(game.shops["left"].coins - antes - Settings.COIN_PER_GOAL) < 1e-6,
        f"gol rende +{Settings.COIN_PER_GOAL:g} moeda",
    )

    antes = game.shops["left"].coins
    if not cena.blocks:
        cena.spawn_blocks()
    if cena.blocks:
        bloco = cena.blocks[0]
        bloco.durability = 1
        bola = cena.balls[0]
        bola.last_hit_side = "left"
        bola.pos.update(bloco.rect.left - 1, bloco.rect.centery)
        cena.hit_blocks(bola)
        conferir(
            abs(game.shops["left"].coins - antes - Settings.COIN_PER_BLOCK)
            < 1e-6,
            f"bloco destruido rende +{Settings.COIN_PER_BLOCK:g} moeda",
        )
    else:
        aviso("sem blocos para testar a moeda")

    game.shops["left"].coins = 0
    raio_base = Settings.BALL_RADIUS
    altura_base = Settings.PADDLE_H

    game.shops["left"].levels[ShopItem.BALL_SIZE] = 0.5
    game.shops["left"].levels[ShopItem.PADDLE_SIZE] = 0.5
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=2
    )
    cena3 = game.scene
    conferir(
        cena3.balls[0].radius > raio_base,
        f"bola maior: raio {cena3.balls[0].radius} (base {raio_base})",
    )
    conferir(
        cena3.left.rect.height > altura_base,
        f"raquete maior: {cena3.left.rect.height} px (base {altura_base})",
    )
    conferir(
        abs(cena3.ball_scale() - 0.5) < 1e-9,
        f"ball_scale = {cena3.ball_scale():g}",
    )

    from pygame.math import Vector2

    cena3.press_start()
    game.shops["left"].levels[ShopItem.MAGNET] = Settings.SHOP_MAGNET_MAX
    bola = cena3.balls[0]
    bola.pos.update(cena3.area.centerx, cena3.left.rect.centery - 200)
    bola.velocity = Vector2(-400, 0)
    vy_antes = bola.velocity.y
    for _ in range(20):
        cena3.apply_magnet(bola, 1 / Settings.FPS)
    conferir(
        bola.velocity.y > vy_antes,
        f"ima puxa a bola (vy {vy_antes:.0f} -> {bola.velocity.y:.0f})",
    )
    conferir(
        abs(bola.velocity.length() - 400) < 1.0,
        f"ima nao ganha velocidade ({bola.velocity.length():.0f} px/s)",
    )
except Exception as exc:
    falhou(f"loja -> {type(exc).__name__}: {exc}")


# =====================================================================
# [11] Persistencia
# =====================================================================
etapa("[11] Persistencia")
try:
    import json as jsonlib

    from entities.shop import PaddleModel

    game.shops["left"].coins = 42.5
    game.shops["left"].levels[ShopItem.BALL_SIZE] = 0.35
    game.shops["left"].purchases[ShopItem.BALL_SIZE] = 7
    game.shops["left"].models = {PaddleModel.CLASSIC, PaddleModel.GREEN}
    game.shops["left"].model = PaddleModel.GREEN

    conferir(game.save_progress() is True, "arquivo de save criado")

    game.shops["left"].coins = 0.0
    game.shops["left"].levels[ShopItem.BALL_SIZE] = 0.0
    game.shops["left"].purchases[ShopItem.BALL_SIZE] = 0
    game.shops["left"].models = {PaddleModel.CLASSIC}
    game.shops["left"].model = PaddleModel.CLASSIC

    conferir(save_mod.load_game(game.shops) is True, "save carregado")
    conferir(
        abs(game.shops["left"].coins - 42.5) < 0.01,
        f"moedas restauradas: {game.shops['left'].coins:g}",
    )
    conferir(
        abs(game.shops["left"].bonus(ShopItem.BALL_SIZE) - 0.35) < 1e-6,
        "nivel restaurado",
    )
    conferir(
        game.shops["left"].purchases[ShopItem.BALL_SIZE] == 7,
        "compras restauradas",
    )
    conferir(
        PaddleModel.GREEN in game.shops["left"].models,
        "modelo comprado restaurado",
    )
    conferir(
        game.shops["left"].model == PaddleModel.GREEN,
        "modelo equipado restaurado",
    )

    with open(SAVE_TESTE, "w", encoding="utf-8") as arquivo:
        arquivo.write("{isto nao e json")
    game.shops["left"].coins = 5.0
    conferir(save_mod.load_game(game.shops) is False, "json invalido ignorado")
    conferir(
        abs(game.shops["left"].coins - 5.0) < 1e-6,
        "moedas preservadas com save invalido",
    )

    with open(SAVE_TESTE, "w", encoding="utf-8") as arquivo:
        jsonlib.dump(
            {
                "version": 2,
                "shops": {
                    "left": {
                        "coins": -99,
                        "levels": {ShopItem.BALL_SIZE.value: 999},
                        "purchases": {ShopItem.BALL_SIZE.value: -4},
                        "models": ["classic", "modelo_que_nao_existe"],
                        "model": "gold",
                    }
                },
            },
            arquivo,
        )
    save_mod.load_game(game.shops)
    conferir(game.shops["left"].coins == 0, "moeda negativa corrigida")
    conferir(
        abs(
            game.shops["left"].bonus(ShopItem.BALL_SIZE)
            - Settings.SHOP_BALL_SIZE_MAX
        )
        < 1e-9,
        "nivel acima do teto corrigido",
    )
    conferir(
        game.shops["left"].purchases[ShopItem.BALL_SIZE] == 0,
        "compras negativas corrigidas",
    )
    conferir(
        game.shops["left"].models == {PaddleModel.CLASSIC},
        "modelo inexistente descartado",
    )
except Exception as exc:
    falhou(f"persistencia -> {type(exc).__name__}: {exc}")


# =====================================================================
# [12] Opcoes, audio e modelos
# =====================================================================
etapa("[12] Opcoes, audio e modelos de raquete")
try:
    from config import sanitize
    from entities.shop import MODEL_INFO, PaddleModel

    opcoes = game.resolution_options()
    conferir(len(opcoes) >= 1, f"{len(opcoes)} resolucoes disponiveis")
    conferir(
        (Settings.WIDTH, Settings.HEIGHT) in opcoes,
        "a resolucao logica esta entre as opcoes",
    )

    conferir(hasattr(game, "audio"), "Game tem audio")
    if pygame.mixer.get_init() is None:
        aviso("mixer nao abriu nesta maquina (o jogo roda mudo)")
    else:
        conferir(
            len(game.audio.sounds) >= 7,
            f"{len(game.audio.sounds)} sons sintetizados",
        )

    game.audio.play("paddle")
    game.audio.play("inexistente")
    ok("audio nao quebra com som valido ou invalido")

    game.set_volume(0.5)
    conferir(abs(game.config["volume"] - 0.5) < 1e-9, "volume ajustado")
    game.set_volume(2.0)
    conferir(abs(game.config["volume"] - 1.0) < 1e-9, "volume limitado a 1")
    game.set_volume(-1.0)
    conferir(abs(game.config["volume"] - 0.0) < 1e-9, "volume limitado a 0")
    game.set_volume(0.7)

    if hasattr(Settings, "PADDLE_PALETTE"):
        conferir(len(game.palette()) >= 2, "paleta com 2 ou mais cores")
        antes_cor = game.paddle_color_rgb()
        game.cycle_paddle_color(1)
        conferir(game.paddle_color_rgb() != antes_cor, "cor da raquete muda")

    rgb = game.paddle_color_rgb()
    conferir(
        isinstance(rgb, tuple)
        and len(rgb) == 3
        and all(isinstance(c, int) and 0 <= c <= 255 for c in rgb),
        f"cor valida {rgb}",
    )

    loja_modelo = Shop("left")
    conferir(loja_modelo.owns(PaddleModel.CLASSIC), "classica ja possuida")
    conferir(
        loja_modelo.buy_model(PaddleModel.GREEN) == "sem moedas",
        "sem moeda nao compra modelo",
    )

    loja_modelo.add_coins(1000)
    conferir(
        loja_modelo.buy_model(PaddleModel.GREEN) == "ok", "compra modelo verde"
    )
    conferir(loja_modelo.model == PaddleModel.GREEN, "compra ja equipa")
    conferir(
        loja_modelo.buy_model(PaddleModel.GREEN) == "ja tem",
        "nao compra duas vezes",
    )

    esperado_saida = 1.0 + MODEL_INFO[PaddleModel.GREEN]["speed"]
    conferir(
        abs(loja_modelo.paddle_speed() - esperado_saida) < 1e-9,
        "verde da bonus de saida",
    )

    loja_modelo.equip(PaddleModel.CLASSIC)
    conferir(
        loja_modelo.paddle_speed() < esperado_saida,
        "classica remove o bonus do modelo",
    )
    conferir(
        loja_modelo.paddle_color((1, 2, 3)) == (1, 2, 3),
        "classica usa a cor do menu",
    )

    loja_modelo.add_coins(1000)
    loja_modelo.buy_model(PaddleModel.RED)
    conferir(
        loja_modelo.paddle_color((1, 2, 3))
        == MODEL_INFO[PaddleModel.RED]["cor"],
        "modelo com cor propria ignora o menu",
    )

    limpo = sanitize({"volume": 99, "resolution": "errado", "paddle_color": 5})
    conferir(limpo["volume"] == 1.0, "volume absurdo cortado em 1")
    conferir(
        limpo["resolution"] == [0, 0], "resolucao invalida volta ao padrao"
    )
    conferir(
        limpo["paddle_color"] == "classic", "cor invalida volta ao padrao"
    )
except Exception as exc:
    falhou(f"opcoes e audio -> {type(exc).__name__}: {exc}")


# =====================================================================
# [13] Tela fixa e apresentacao
# =====================================================================
etapa("[13] Tela fixa e apresentacao")
try:
    conferir(
        tuple(game.screen.get_size()) == (Settings.WIDTH, Settings.HEIGHT),
        f"screen fixo em {tuple(game.screen.get_size())}",
    )
    conferir(hasattr(game, "present"), "Game tem present()")
    conferir(hasattr(game, "window"), "Game tem window separado de screen")

    antes = tuple(game.screen.get_size())
    game.apply_display()
    conferir(
        tuple(game.screen.get_size()) == antes,
        "reaplicar o display nao muda o tamanho do screen",
    )

    game.present()
    ok("present() desenhou sem excecao")
except Exception as exc:
    falhou(f"tela -> {type(exc).__name__}: {exc}")


try:
    if hasattr(game, "toggle_fullscreen"):
        antes = tuple(game.screen.get_size())
        game.toggle_fullscreen()
        conferir(
            tuple(game.screen.get_size()) == antes,
            "tela cheia nao muda o tamanho do screen",
        )
        game.toggle_fullscreen()
    else:
        aviso("Game sem toggle_fullscreen: teste manual em OPCOES")
except Exception as exc:
    aviso(f"tela cheia nao testada: {type(exc).__name__}: {exc}")


# =====================================================================
# Limpeza e resultado
# =====================================================================
for nome in (
    SAVE_TESTE,
    CONFIG_TESTE,
    SAVE_TESTE + ".tmp",
    CONFIG_TESTE + ".tmp",
):
    if os.path.isfile(nome):
        try:
            os.remove(nome)
        except OSError:
            pass

save_mod.SAVE_NAME = "savegame.json"
config_mod.CONFIG_NAME = "config.json"

print("\n" + "=" * 58)
if FALHAS:
    print(f"{len(FALHAS)} problema(s) encontrado(s):")
    for item in FALHAS:
        print(f"  - {item}")
    if AVISOS:
        print(f"\n{len(AVISOS)} aviso(s) (nao impedem o jogo):")
        for item in AVISOS:
            print(f"  - {item}")
    print("\nCorrija e rode de novo: python check.py")
    sys.exit(1)

print("Tudo certo.")
if AVISOS:
    print(f"{len(AVISOS)} aviso(s):")
    for item in AVISOS:
        print(f"  - {item}")
print("Pode rodar: python main.py")
sys.exit(0)