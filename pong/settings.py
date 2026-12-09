"""Constantes globais, dificuldades, blocos, upgrades e fases."""


class Settings:
    # ----- tela -----
    WIDTH, HEIGHT = 960, 600
    FPS = 60

    # ----- cores (RGB) -----
    BG_COLOR = (16, 18, 26)
    FG_COLOR = (235, 238, 245)
    DIM_COLOR = (120, 128, 148)
    LINE_COLOR = (46, 52, 68)
    ACCENT = (90, 200, 255)
    BALL_COLOR = (255, 214, 102)
    PANEL_COLOR = (24, 27, 38)
    WALL_COLOR = (70, 78, 96)
    GOAL_COLOR = (255, 92, 122)
    CORNER_COLOR = (46, 54, 72)      # miolo da quina
    CORNER_EDGE = (104, 118, 146)    # borda da quina
    DIAMOND_COLOR = (52, 42, 76)      # losango
    DIAMOND_EDGE = (150, 120, 210)
    # ----- raquetes -----
    PADDLE_W, PADDLE_H = 14, 110
    PADDLE_MARGIN = 40
    PADDLE_SPEED = 560

# ----- janela -----
    RESOLUTION_SCALES = (1.0, 1.25, 1.5, 1.75, 2.0)

    # ----- audio -----
    AUDIO_VOLUME_DEFAULT = 0.7
    AUDIO_VOLUME_STEP = 0.1
    AUDIO_VOLUME_BAR_CELLS = 10

    # ----- cores de raquete -----
    PADDLE_PALETTE = (
        ("classic", "BRANCA", (238, 240, 248)),
        ("cyan", "CIANO", (90, 220, 255)),
        ("amber", "AMBAR", (255, 200, 90)),
        ("magenta", "MAGENTA", (240, 110, 220)),
        ("lime", "LIMA", (150, 240, 120)),
        ("orange", "LARANJA", (255, 150, 70)),
        ("red",     "VERMELHA", (235,  70,  80)),
        ("green",   "VERDE",    ( 80, 220, 120)),
        ("purple", "ROXA",     (168, 100, 255)),
        ("pink",   "ROSA",     (255, 110, 170)),
        ("silver", "PRATA",    (205, 213, 224)),
    )

    # ----- modelos de raquete (travas de seguranca) -----
    MODEL_HEIGHT_SAFETY = 2.0
    MODEL_MAGNET_SAFETY = 3.0
    MODEL_HEIGHT_MIN = 0.6

    # ----- bola -----
    BALL_RADIUS = 9
    BALL_SPEED = 420
    BALL_MAX_SPEED = 950
    BALL_HARD_MAX_SPEED = 1500
    BALL_ACCEL = 1.06
    BALL_MAX_COUNT = 4
    MAX_BOUNCE_ANGLE = 60

    # ----- blocos destrutíveis -----
    BLOCK_W = PADDLE_W * 2
    BLOCK_H = PADDLE_H // 2
    BLOCK_MIN_DURABILITY = 3
    BLOCK_MAX_DURABILITY = 10
    BLOCK_SPAWN_INTERVAL = 30.0
    BLOCK_SPAWN_MIN, BLOCK_SPAWN_MAX = 2, 4
    BLOCK_FIELD_MARGIN = 240

    BLOCK_COLORS = {
        10: (230, 62, 62),
        9: (245, 108, 48),
        8: (250, 148, 58),
        7: (250, 190, 62),
        6: (250, 226, 72),
        5: (196, 227, 86),
        4: (124, 216, 112),
        3: (78, 206, 174),
        2: (72, 184, 232),
        1: (104, 150, 246),
    }

    # ----- upgrades -----
    UPGRADE_DURATION = 30.0
    UPGRADE_BANNER_TIME = 3.0
    UPGRADE_FLASH_TIME = 0.40
    UPGRADE_SPEED_MULTIPLIER = 2.0
    UPGRADE_PICKUP_DELAY = 0.35
    GOAL_SHRINK_HEIGHT = PADDLE_H * 2



# ----- fases -----
    LEVEL_AI_SPEED_STEP = 70
    LEVEL_AI_REACTION_STEP = 0.04
    LEVEL_AI_SPEED_MAX = 1150
    LEVEL_AI_REACTION_MAX = 1.0
    LEVEL_CORNER_STEP = 28
    LEVEL_CORNER_MAX = 170
    LEVEL_BALL_SPEED_STEP = 45
    LEVEL_BALL_SPEED_MAX = 900

    LEVEL_DIAMOND_START_PHASE = 5     # losango central a partir daqui
    LEVEL_DIAMOND_BASE = 38           # meia-largura na fase de estreia
    LEVEL_DIAMOND_STEP = 14
    LEVEL_DIAMOND_MAX = 88
    LEVEL_DIAMOND_RATIO = 0.75        # altura = meia-largura * ratio
    MID_CORNER_SCALE = 0.6            # entalhe do meio = quina * escala

    WIN_SCORE = 7

    # ----- gamepad -----
    GAMEPAD_AXIS = 1
    GAMEPAD_DEADZONE = 0.25
    GAMEPAD_CONFIRM_BUTTON = 0
    GAMEPAD_BACK_BUTTON = 6
    GAMEPAD_START_BUTTON = 7

    # ----- super / efeito magnus -----
    SUPER_START_CAPACITY = 50        # barra cheia com 50
    SUPER_CAPACITY_STEP = 10         # cada uso aumenta a exigência em 10
    SUPER_CAPACITY_MAX = 120
    SUPER_GAIN_PER_HIT = 1           # bola rebatida na raquete
    SUPER_GAIN_PER_POINT = 5         # ponto marcado
    SUPER_GAIN_BLOCK_HIT = 1         # cada impacto em bloco
    SUPER_GAIN_BLOCK_DESTROYED = 5   # bloco quebrado
    SUPER_GAIN_UPGRADE = 5           # upgrade coletado
    
    MAGNUS_DURATION = 2.5            # segundos de curva
    MAGNUS_STRENGTH = 350.0          # aceleração perpendicular (px/s²)
    MAGNUS_COLOR = (186, 130, 255)

    SUPER_COLOR = (72, 184, 232)     # barra enchendo
    SUPER_READY_COLOR = (255, 210, 90)   # barra cheia
    SUPER_BANNER_TIME = 2.0
    SUPER_GAMEPAD_BUTTON = 2         # X / Quadrado
    AI_SUPER_DELAY = 1.2             # CPU espera um pouco antes de usar
    
        # ----- dinheiro e loja -----
    COIN_PER_GOAL = 1.0              # moedas por gol marcado
    COIN_PER_BLOCK = 0.5             # moedas por bloco destruido
    SHOP_BASE_PRICE = 10.0           # preco inicial de cada item
    SHOP_PRICE_GROWTH = 1.20         # juros compostos de 20% por compra

    SHOP_PADDLE_SIZE_STEP = 0.05     # +5% de altura por compra
    SHOP_PADDLE_SIZE_MAX = 0.50      # teto de +50%

    SHOP_MAGNET_STEP = 0.1           # +0,1 de ima por compra
    SHOP_MAGNET_MAX = 2.0            # teto: 20 compras ate o topo

    MAGNET_PULL = 300.0              # forca por unidade de ima

    SHOP_BALL_SIZE_STEP = 0.05       # +5% de raio por compra
    SHOP_BALL_SIZE_MAX = 1.00        # teto de +100%

    SHOP_BALL_SPEED_STEP = 0.05      # +5% na saida da raquete
    SHOP_BALL_SPEED_MAX = 0.50       # teto de +50%

    MAGNET_PULL = 120.0              # aceleracao por unidade de ima
    MAGNET_COLOR = (120, 220, 255)

    COIN_COLOR = (255, 205, 70)
    COIN_EDGE = (186, 138, 22)
    SHOP_PANEL = (22, 26, 36)
    SHOP_ROW = (30, 36, 50)
    SHOP_LOCK = (110, 110, 120)
    
    DIFFICULTIES = (
        ("Fácil",   {"speed": 340, "reaction": 0.55}),
        ("Médio",   {"speed": 520, "reaction": 0.80}),
        ("Difícil", {"speed": 720, "reaction": 1.00}),
    )