"""Checagem completa do projeto Pong antes de rodar.

Coloque em pong/check.py e execute de dentro da pasta pong:

    python check.py

O script se localiza sozinho: pode ser chamado de qualquer pasta.
Nao abre janela (driver "dummy").
Codigo de saida 0 = tudo certo. 1 = encontrou problema.
"""

import os
import sys
import py_compile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

FALHAS = []
IGNORAR = {".venv", "venv", ".git", "__pycache__", "build", "dist", ".idea", ".vscode"}


def ok(msg):
    print(f"  ok     {msg}")


def falhou(msg):
    print(f"  FALHA  {msg}")
    FALHAS.append(msg)


def conferir(condicao, descricao):
    if condicao:
        ok(descricao)
    else:
        falhou(descricao)


def etapa(titulo):
    print(f"\n{titulo}")


# =====================================================================
# [0] Pasta do projeto (o check se localiza sozinho)
# =====================================================================
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

etapa("[0] Pasta do projeto")
print(f"  check.py = {BASE}")
print(f"  cwd      = {os.getcwd()}")

if not os.path.isfile("settings.py"):
    candidatos = []
    for raiz, pastas, arquivos in os.walk(BASE):
        pastas[:] = [p for p in pastas if p not in IGNORAR]
        if "settings.py" in arquivos:
            candidatos.append(raiz)
        if len(candidatos) >= 5:
            break

    print("\n  settings.py nao esta na pasta do check.py.")
    if candidatos:
        print("  Encontrei settings.py em:")
        for caminho in candidatos:
            print(f"    {caminho}")
        print("  Mova o check.py para essa pasta e rode de novo.")
    else:
        print("  Nao achei settings.py em nenhuma subpasta.")
    sys.exit(1)


# =====================================================================
# [1] Sintaxe: compila cada .py sem executar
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
# [2] Imports, na ordem de dependencia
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
    "scenes",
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


etapa("[2b] pygame")
try:
    import pygame

    ok(f"pygame {pygame.version.ver}")
except Exception as exc:
    falhou(f"pygame -> {type(exc).__name__}: {exc}")
    print("\nInstale o pygame: pip install pygame")
    sys.exit(1)


# =====================================================================
# [3] Constantes do Settings
# =====================================================================
etapa("[3] Constantes do Settings")
from settings import Settings

NECESSARIAS = [
    # tela e cores
    "WIDTH", "HEIGHT", "FPS", "BG_COLOR", "FG_COLOR", "DIM_COLOR",
    "LINE_COLOR", "ACCENT", "BALL_COLOR", "PANEL_COLOR", "WALL_COLOR",
    "GOAL_COLOR", "CORNER_COLOR", "CORNER_EDGE", "DIAMOND_COLOR",
    "DIAMOND_EDGE",
    # raquetes
    "PADDLE_W", "PADDLE_H", "PADDLE_MARGIN", "PADDLE_SPEED",
    # bola
    "BALL_RADIUS", "BALL_SPEED", "BALL_MAX_SPEED", "BALL_HARD_MAX_SPEED",
    "BALL_ACCEL", "BALL_MAX_COUNT", "MAX_BOUNCE_ANGLE",
    # blocos
    "BLOCK_W", "BLOCK_H", "BLOCK_MIN_DURABILITY", "BLOCK_MAX_DURABILITY",
    "BLOCK_SPAWN_INTERVAL", "BLOCK_SPAWN_MIN", "BLOCK_SPAWN_MAX",
    "BLOCK_FIELD_MARGIN", "BLOCK_COLORS",
    # upgrades
    "UPGRADE_DURATION", "UPGRADE_BANNER_TIME", "UPGRADE_FLASH_TIME",
    "UPGRADE_SPEED_MULTIPLIER", "UPGRADE_PICKUP_DELAY", "GOAL_SHRINK_HEIGHT",
    # fases
    "LEVEL_AI_SPEED_STEP", "LEVEL_AI_REACTION_STEP", "LEVEL_AI_SPEED_MAX",
    "LEVEL_AI_REACTION_MAX", "LEVEL_CORNER_STEP", "LEVEL_CORNER_MAX",
    "LEVEL_BALL_SPEED_STEP", "LEVEL_BALL_SPEED_MAX",
    "LEVEL_DIAMOND_START_PHASE", "LEVEL_DIAMOND_BASE", "LEVEL_DIAMOND_STEP",
    "LEVEL_DIAMOND_MAX", "LEVEL_DIAMOND_RATIO", "MID_CORNER_SCALE",
    # partida
    "WIN_SCORE",
    # gamepad
    "GAMEPAD_AXIS", "GAMEPAD_DEADZONE", "GAMEPAD_CONFIRM_BUTTON",
    "GAMEPAD_BACK_BUTTON", "GAMEPAD_START_BUTTON",
    "DIFFICULTIES",
    # super / magnus
    "SUPER_START_CAPACITY", "SUPER_CAPACITY_STEP", "SUPER_CAPACITY_MAX",
    "SUPER_GAIN_PER_HIT", "SUPER_GAIN_PER_POINT",
    "SUPER_GAIN_BLOCK_HIT", "SUPER_GAIN_BLOCK_DESTROYED", "SUPER_GAIN_UPGRADE",
    "MAGNUS_DURATION", "MAGNUS_STRENGTH", "MAGNUS_COLOR",
    "SUPER_COLOR", "SUPER_READY_COLOR", "SUPER_BANNER_TIME",
    "SUPER_GAMEPAD_BUTTON", "AI_SUPER_DELAY",
    # dinheiro e loja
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
# [3b] Coerencia dos valores
# =====================================================================
etapa("[3b] Coerencia dos valores")
if FALHAS:
    print("  (coerencia pulada: falta constante)")
else:
    conferir(
        Settings.BLOCK_W == Settings.PADDLE_W * 2,
        "bloco com o dobro da espessura da raquete",
    )
    conferir(
        Settings.BLOCK_H == Settings.PADDLE_H // 2,
        "bloco com metade da altura da raquete",
    )
    conferir(
        Settings.BLOCK_MIN_DURABILITY <= Settings.BLOCK_MAX_DURABILITY,
        "durabilidade minima <= maxima",
    )
    faltando = [
        d
        for d in range(
            Settings.BLOCK_MIN_DURABILITY, Settings.BLOCK_MAX_DURABILITY + 1
        )
        if d not in Settings.BLOCK_COLORS
    ]
    conferir(not faltando, f"BLOCK_COLORS cobre 1..{Settings.BLOCK_MAX_DURABILITY}")
    conferir(
        len(Settings.DIFFICULTIES) >= 1
        and all(
            "speed" in cfg and "reaction" in cfg
            for _nome, cfg in Settings.DIFFICULTIES
        ),
        "DIFFICULTIES com speed e reaction",
    )
    conferir(Settings.WIN_SCORE >= 1, "WIN_SCORE >= 1")
    conferir(
        Settings.GOAL_SHRINK_HEIGHT < Settings.HEIGHT,
        "gol reduzido menor que a tela",
    )
    conferir(
        Settings.BALL_MAX_SPEED < Settings.BALL_HARD_MAX_SPEED,
        "teto de quique menor que o teto absoluto",
    )
    conferir(
        Settings.SUPER_START_CAPACITY > 0
        and Settings.SUPER_CAPACITY_STEP > 0
        and Settings.SUPER_CAPACITY_MAX >= Settings.SUPER_START_CAPACITY,
        "capacidade do super coerente",
    )
    conferir(
        Settings.SUPER_GAIN_PER_HIT > 0
        and Settings.SUPER_GAIN_PER_POINT > 0
        and Settings.SUPER_GAIN_BLOCK_HIT > 0
        and Settings.SUPER_GAIN_BLOCK_DESTROYED > 0
        and Settings.SUPER_GAIN_UPGRADE > 0,
        "todas as fontes de super sao positivas",
    )
    conferir(Settings.MAGNUS_STRENGTH > 0, "MAGNUS_STRENGTH positivo")
    conferir(Settings.AI_SUPER_DELAY >= 0, "AI_SUPER_DELAY >= 0")
    conferir(
        Settings.LEVEL_DIAMOND_START_PHASE >= 1,
        "fase de estreia do losango >= 1",
    )
    conferir(
        0 < Settings.LEVEL_DIAMOND_RATIO <= 2, "LEVEL_DIAMOND_RATIO coerente"
    )
    conferir(0 < Settings.MID_CORNER_SCALE <= 1, "MID_CORNER_SCALE entre 0 e 1")
    conferir(
        Settings.LEVEL_CORNER_MAX < Settings.HEIGHT // 2,
        "quina nao passa do meio da tela",
    )

    # ----- loja -----
    conferir(
        Settings.COIN_PER_GOAL > 0 and Settings.COIN_PER_BLOCK > 0,
        "moedas por gol e por bloco positivas",
    )
    conferir(Settings.SHOP_BASE_PRICE > 0, "preco inicial positivo")
    conferir(
        Settings.SHOP_PRICE_GROWTH > 1.0,
        f"juros compostos acima de 1 ({Settings.SHOP_PRICE_GROWTH:g})",
    )
    conferir(
        abs(Settings.SHOP_MAGNET_STEP * 20 - Settings.SHOP_MAGNET_MAX) < 1e-9,
        f"ima chega ao teto em 20 compras "
        f"({Settings.SHOP_MAGNET_STEP:g} x 20 = {Settings.SHOP_MAGNET_MAX:g})",
    )
    conferir(
        Settings.SHOP_MAGNET_MAX > 0 and Settings.MAGNET_PULL > 0,
        f"ima utilizavel (teto {Settings.SHOP_MAGNET_MAX:g}, "
        f"forca {Settings.MAGNET_PULL:g})",
    )
    conferir(
        Settings.SHOP_PADDLE_SIZE_STEP > 0 and Settings.SHOP_PADDLE_SIZE_MAX > 0,
        "bonus de raquete coerente",
    )
    conferir(
        Settings.SHOP_BALL_SIZE_STEP > 0 and Settings.SHOP_BALL_SIZE_MAX > 0,
        "bonus de bola coerente",
    )
    conferir(
        Settings.SHOP_BALL_SPEED_STEP > 0 and Settings.SHOP_BALL_SPEED_MAX > 0,
        "bonus de saida coerente",
    )


# =====================================================================
# [4] Metodos e atributos DE CLASSE esperados
#     (atributos criados no __init__ nao entram aqui)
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
from scenes.shop import ShopScene
from scenes.victory import VictoryScene

ESPERADO = {
    Ball: (
        "reset", "stop", "clone", "scale_speed", "integrate",
        "bounce_walls", "update", "draw", "rect", "max_speed_now",
    ),
    Paddle: ("reset", "move", "update", "draw", "set_height_scale"),
    HumanPaddle: ("update",),
    GamepadPaddle: ("update",),
    AIPaddle: ("update",),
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
    ),
    MenuScene: ("handle_event", "update", "draw", "confirm", "move", "back"),
    MatchScene: (
        "handle_event", "update", "draw", "press_start", "begin",
        "restart", "make_ball", "reset_ball_set", "spawn_point",
        "apply_upgrade", "show_banner", "point_to",
        "try_activate_super", "apply_magnus", "apply_magnet",
        "update_ai_super", "show_super_banner", "add_super",
        "hit_blocks", "collect_drops", "hit_paddles", "find_block_spot",
        "draw_super_bars", "draw_super_banner", "draw_coin_hud",
        "shop_for", "ball_scale", "ball_ceiling",
    ),
    VictoryScene: (
        "handle_event", "update", "draw", "draw_preview",
        "draw_options", "draw_footer", "draw_note", "confirm",
        "move", "options",
    ),
    ShopScene: ("handle_event", "update", "draw", "move", "confirm", "back"),
}

for classe, nomes in ESPERADO.items():
    for nome in nomes:
        if hasattr(classe, nome):
            ok(f"{classe.__name__}.{nome}")
        else:
            falhou(f"{classe.__name__} sem '{nome}'")


# =====================================================================
# [4b] Atributos de INSTANCIA (criados no __init__)
# =====================================================================
etapa("[4b] Atributos de instancia")
try:
    bola_teste = Ball((0, 0))
    for nome in ("last_hit_side", "speed_factor", "base_speed", "radius"):
        conferir(
            hasattr(bola_teste, nome),
            f"Ball tem {nome} na instancia",
        )

    meter_teste = SuperMeter("left")
    for nome in ("capacity", "charge", "uses", "side"):
        conferir(
            hasattr(meter_teste, nome),
            f"SuperMeter tem {nome} na instancia",
        )

    loja_teste = Shop("left")
    for nome in ("coins", "levels", "purchases", "side"):
        conferir(
            hasattr(loja_teste, nome),
            f"Shop tem {nome} na instancia",
        )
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

        # a IA precisa compartilhar a MESMA lista de bolas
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
            conferir(
                scene.right.balls is scene.balls,
                "IA continua ligada a lista apos um ponto",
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

        if scene.blocks:
            bloco = scene.blocks[0]
            bola = scene.balls[0]
            antes_dureza = bloco.durability
            bola.pos.update(bloco.rect.left - 1, bloco.rect.centery)
            scene.hit_blocks(bola)
            conferir(
                bloco not in scene.blocks or bloco.durability < antes_dureza,
                f"impacto em bloco: {antes_dureza} -> {bloco.durability}",
            )
        else:
            print("  (sem blocos para testar impacto)")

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
# [6] Barra de super e efeito Magnus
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

    meter.reset()
    meter.add_point()
    conferir(
        meter.charge == Settings.SUPER_GAIN_PER_POINT,
        f"+{Settings.SUPER_GAIN_PER_POINT} por ponto",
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
    depois = bola.velocity.length()
    conferir(abs(antes - depois) < 1.0, "magnus nao altera a velocidade")
    conferir(
        abs(bola.velocity.y) > 10,
        f"magnus curvou a bola (vy = {bola.velocity.y:.0f})",
    )

    scene.supers["right"].charge = scene.supers["right"].capacity
    for _ in range(int(Settings.AI_SUPER_DELAY * Settings.FPS) + 30):
        scene.update(1 / Settings.FPS)
    cpu_usou = (
        scene.magnus_owner == "right"
        or scene.supers["right"].charge < scene.supers["right"].capacity
    )
    conferir(cpu_usou, "CPU ativou o super sozinha")
except Exception as exc:
    falhou(f"super na partida -> {type(exc).__name__}: {exc}")


# =====================================================================
# [6b] Fontes de super: raquete, ponto, bloco e upgrade
# =====================================================================
etapa("[6b] Fontes de super (bloco e upgrade)")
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
        print("  (sem blocos para testar o ganho de super)")

    meter.charge = 0
    solta = UpgradeDrop(bola.rect.center, UpgradeType.SPLIT, delay=0)
    scene.drops.append(solta)
    bola.pos.update(solta.rect.center)
    scene.collect_drops(bola)
    conferir(
        meter.charge >= Settings.SUPER_GAIN_UPGRADE,
        f"upgrade coletado rendeu +{meter.charge:.0f}",
    )

    meter.charge = 0
    scene.supers["right"].charge = 0
    if not scene.blocks:
        scene.spawn_blocks()

    if scene.blocks:
        bloco = scene.blocks[0]
        bloco.durability = 10
        bola.last_hit_side = "right"
        bola.pos.update(bloco.rect.left - 1, bloco.rect.centery)
        scene.hit_blocks(bola)
        conferir(
            scene.supers["right"].charge > 0
            and scene.supers["left"].charge == 0,
            "credito do bloco vai para quem tocou a bola",
        )
    else:
        print("  (sem blocos para testar o credito)")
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

        if "shop" in acoes:
            game.scene.index = acoes.index("shop")
            game.scene.confirm()
            conferir(
                isinstance(game.scene, ShopScene),
                "Loja abre a ShopScene",
            )

            if isinstance(game.scene, ShopScene):
                game.scene.back()

            conferir(
                isinstance(game.scene, VictoryScene),
                "voltar da loja retorna a vitoria",
            )

        if isinstance(game.scene, VictoryScene):
            acoes = [acao for _rotulo, acao in game.scene.options()]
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
# [8] Quadra: quinas, entalhes centrais e losango
# =====================================================================
etapa("[8] Quadra: quinas, entalhes e losango")
try:
    area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)

    campo_reto = Field(area, corner=0, diamond=0)
    conferir(len(campo_reto.solids()) == 0, "fase 1: quadra sem solidos")

    campo = Field(area, corner=60, diamond=50)
    formas = campo.solids()
    conferir(len(formas) == 7, f"7 solidos na quadra: {len(formas)}")
    conferir(
        sum(1 for f in formas if len(f) == 4) == 1,
        "existe exatamente um losango",
    )
    conferir(
        len(campo.obstacle_rects(16)) == 7,
        "obstacle_rects devolve 7 caixas",
    )

    # quina
    bola_quina = Ball((0, 0), speed=300)
    bola_quina.pos.update(area.left + 30, area.top + 30)
    bola_quina.velocity = Vector2(-400, -400)
    antes_vx = bola_quina.velocity.x
    campo.resolve_ball(bola_quina)
    conferir(bola_quina.velocity.x > antes_vx, "quina reflete a bola")

    # losango
    bola_losango = Ball((0, 0), speed=300)
    bola_losango.pos.update(area.centerx - 200, area.centery)
    bola_losango.velocity = Vector2(400, 0)
    for _ in range(60):
        bola_losango.integrate(1 / Settings.FPS)
        campo.resolve_ball(bola_losango)
    conferir(bola_losango.velocity.x < 0, "bola ricocheteia no losango")

    # entalhe central superior
    bola_topo = Ball((0, 0), speed=300)
    bola_topo.pos.update(area.centerx, area.top + 180)
    bola_topo.velocity = Vector2(0, -400)
    bateu = False
    for _ in range(90):
        bola_topo.integrate(1 / Settings.FPS)
        campo.resolve_ball(bola_topo)
        bola_topo.bounce_walls(area)
        if bola_topo.velocity.y > 0:
            bateu = True
            break
    conferir(bateu, "bola ricocheteia no entalhe central superior")

    # entalhe central inferior
    bola_base = Ball((0, 0), speed=300)
    bola_base.pos.update(area.centerx, area.bottom - 180)
    bola_base.velocity = Vector2(0, 400)
    bateu = False
    for _ in range(90):
        bola_base.integrate(1 / Settings.FPS)
        campo.resolve_ball(bola_base)
        bola_base.bounce_walls(area)
        if bola_base.velocity.y < 0:
            bateu = True
            break
    conferir(bateu, "bola ricocheteia no entalhe central inferior")

    # losango so aparece na fase configurada
    estreia = Settings.LEVEL_DIAMOND_START_PHASE
    base = Settings.DIFFICULTIES[1][1]

    if estreia > 1:
        game.start_match(
            mode="solo", difficulty=base, difficulty_name="Medio",
            phase=estreia - 1,
        )
        sem_losango = game.scene.field.diamond
    else:
        sem_losango = 0

    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=estreia
    )
    cena = game.scene
    cena.press_start()
    conferir(
        cena.field.diamond > sem_losango,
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
    # ----- precos numa loja limpa -----
    loja = Shop("left")
    conferir(
        loja.price(ShopItem.PADDLE_SIZE) == Settings.SHOP_BASE_PRICE,
        f"primeiro preco = {Settings.SHOP_BASE_PRICE:g}",
    )
    conferir(loja.buy(ShopItem.PADDLE_SIZE) == "sem moedas", "sem moeda nao compra")

    loja.add_coins(1000)
    conferir(loja.buy(ShopItem.PADDLE_SIZE) == "ok", "compra aceita")

    esperado = Settings.SHOP_BASE_PRICE * Settings.SHOP_PRICE_GROWTH
    conferir(
        abs(loja.price(ShopItem.PADDLE_SIZE) - esperado) < 0.01,
        f"preco sobe 20%: {loja.price(ShopItem.PADDLE_SIZE):.2f}",
    )
    conferir(
        loja.price(ShopItem.MAGNET) == Settings.SHOP_BASE_PRICE,
        "outro item mantem o preco inicial",
    )
    conferir(
        abs(loja.bonus(ShopItem.PADDLE_SIZE) - Settings.SHOP_PADDLE_SIZE_STEP)
        < 1e-9,
        "bonus de altura aplicado",
    )

    # ----- teto da raquete -----
    for _ in range(40):
        loja.buy(ShopItem.PADDLE_SIZE)
        loja.add_coins(10000)
    conferir(
        abs(loja.bonus(ShopItem.PADDLE_SIZE) - Settings.SHOP_PADDLE_SIZE_MAX)
        < 1e-9,
        f"teto de raquete = {loja.bonus(ShopItem.PADDLE_SIZE):g}",
    )
    conferir(loja.buy(ShopItem.PADDLE_SIZE) == "teto", "compra barrada no teto")

    # ----- teto do ima -----
    loja_ima = Shop("left")
    loja_ima.add_coins(1000000)
    for _ in range(25):
        loja_ima.buy(ShopItem.MAGNET)
    conferir(
        abs(loja_ima.bonus(ShopItem.MAGNET) - Settings.SHOP_MAGNET_MAX) < 1e-9,
        f"ima para no teto de {Settings.SHOP_MAGNET_MAX:g}",
    )
    conferir(
        loja_ima.purchases[ShopItem.MAGNET] == 20,
        f"foram 20 compras ate o teto "
        f"({loja_ima.purchases[ShopItem.MAGNET]})",
    )

    # ----- teto da bola e da saida -----
    loja_bola = Shop("left")
    loja_bola.add_coins(1000000)
    for _ in range(40):
        loja_bola.buy(ShopItem.BALL_SIZE)
        loja_bola.buy(ShopItem.BALL_SPEED)
    conferir(
        abs(loja_bola.bonus(ShopItem.BALL_SIZE) - Settings.SHOP_BALL_SIZE_MAX)
        < 1e-9,
        "teto de tamanho da bola",
    )
    conferir(
        abs(loja_bola.bonus(ShopItem.BALL_SPEED) - Settings.SHOP_BALL_SPEED_MAX)
        < 1e-9,
        "teto de saida rapida",
    )

    # ----- moedas em partida -----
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

    antes_direita = game.shops["right"].coins
    cena.point_to("right")
    conferir(
        abs(
            game.shops["right"].coins - antes_direita - Settings.COIN_PER_GOAL
        )
        < 1e-6,
        "gol da CPU credita a CPU",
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
        print("  (sem blocos para testar a moeda)")

    # ----- loja na pratica -----
    game.shops["left"].coins = 500
    game.open_shop(
        mode="solo", difficulty=base, difficulty_name="Medio",
        phase=1, left_score=3, right_score=1,
    )
    conferir(isinstance(game.scene, ShopScene), "loja abre pela API")
    game.scene.draw(game.screen)
    ok("loja desenhou sem excecao")

    game.scene.index = 0
    saldo_antes = game.shops["left"].coins
    bonus_antes = game.shops["left"].bonus(ShopItem.PADDLE_SIZE)
    game.scene.confirm()
    game.scene.draw(game.screen)
    conferir(
        game.shops["left"].coins < saldo_antes,
        f"compra desconta moedas ({saldo_antes:g} -> "
        f"{game.shops['left'].coins:g})",
    )
    conferir(
        game.shops["left"].bonus(ShopItem.PADDLE_SIZE) > bonus_antes,
        "compra pela loja aplica efeito",
    )

    # sem moedas: a loja recusa
    game.shops["left"].coins = 0
    bonus_antes = game.shops["left"].bonus(ShopItem.PADDLE_SIZE)
    game.scene.index = 0
    game.scene.confirm()
    conferir(
        game.shops["left"].bonus(ShopItem.PADDLE_SIZE) == bonus_antes,
        "sem moedas a loja nao vende",
    )

    # ----- efeito das melhorias na partida -----
    game.shops["left"].coins = 0
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=2
    )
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

    # ----- ima puxa a bola que vem na direcao da raquete -----
    cena3.press_start()
    game.shops["left"].levels[ShopItem.MAGNET] = Settings.SHOP_MAGNET_MAX
    bola = cena3.balls[0]
    bola.pos.update(
        cena3.area.centerx, cena3.left.rect.centery - 200
    )
    bola.velocity = Vector2(-400, 0)
    vy_antes = bola.velocity.y
    for _ in range(20):
        cena3.apply_magnet(bola, 1 / Settings.FPS)
    conferir(
        bola.velocity.y > vy_antes,
        f"ima puxa a bola para a raquete (vy {vy_antes:.0f} -> "
        f"{bola.velocity.y:.0f})",
    )
    velocidade_antes = bola.velocity.length()
    conferir(
        abs(velocidade_antes - 400) < 1.0,
        f"ima nao ganha velocidade ({velocidade_antes:.0f} px/s)",
    )

    # ima nao age na bola que se afasta
    bola.pos.update(cena3.area.centerx, cena3.area.centery)
    bola.velocity = Vector2(400, 0)
    vy_antes = bola.velocity.y
    for _ in range(20):
        cena3.apply_magnet(bola, 1 / Settings.FPS)
    conferir(
        abs(bola.velocity.y - vy_antes) < 1e-6,
        "ima nao age na bola que se afasta",
    )
except Exception as exc:
    falhou(f"loja -> {type(exc).__name__}: {exc}")


# =====================================================================
# Resultado
# =====================================================================
print("\n" + "=" * 58)
if FALHAS:
    print(f"{len(FALHAS)} problema(s) encontrado(s):")
    for item in FALHAS:
        print(f"  - {item}")
    print("\nCorrija e rode de novo: python check.py")
    sys.exit(1)

print("Tudo certo. Pode rodar: python main.py")
sys.exit(0)