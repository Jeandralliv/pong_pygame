"""Diagnostico do Pong: tela cheia e raquete da IA parada.

Uso, de dentro da pasta pong:

    python diag.py

Nao abre janela, nao altera seu save nem seu config. Ele le o codigo,
mede a geometria da quadra, o lancamento da bola e o movimento da IA,
e termina dizendo em qual arquivo esta o defeito.
"""

import ast
import os
import sys
import traceback

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
if BASE not in sys.path:
    sys.path.insert(0, BASE)

PROBLEMAS = []
AVISOS = []


def titulo(texto):
    print(f"\n{'=' * 64}")
    print(texto)
    print("=" * 64)


def ok(texto):
    print(f"  ok        {texto}")


def problema(texto):
    print(f"  PROBLEMA  {texto}")
    PROBLEMAS.append(texto)


def aviso(texto):
    print(f"  aviso     {texto}")
    AVISOS.append(texto)


def info(texto):
    print(f"            {texto}")


def fmt(valor, casas=0):
    if valor is None:
        return "  None"
    if casas:
        return f"{valor:6.{casas}f}"
    return f"{valor:6.0f}"


# ---------------------------------------------------------------------
# [1] Ambiente
# ---------------------------------------------------------------------
titulo("[1] Ambiente")

if not os.path.isfile("settings.py"):
    print("  settings.py nao esta nesta pasta.")
    print(f"  pasta atual: {BASE}")
    sys.exit(1)

info(f"pasta     = {BASE}")
info(f"python    = {sys.version.split()[0]}")

try:
    import pygame

    info(f"pygame    = {pygame.version.ver}")
except Exception as exc:
    print(f"  pygame nao importou: {exc}")
    sys.exit(1)

ARQUIVOS = [
    "main.py", "game.py", "config.py", "savegame.py", "audio.py",
    "settings.py", "levels.py",
    os.path.join("entities", "paddle.py"),
    os.path.join("entities", "shop.py"),
    os.path.join("entities", "ball.py"),
    os.path.join("scenes", "match.py"),
    os.path.join("scenes", "options.py"),
]
for nome in ARQUIVOS:
    if os.path.isfile(nome):
        ok(nome)
    else:
        problema(f"{nome} nao encontrado")


# ---------------------------------------------------------------------
# [2] Leitura do codigo-fonte
# ---------------------------------------------------------------------
titulo("[2] Padroes no codigo-fonte")


def ler(nome):
    caminho = os.path.join(BASE, nome)
    if not os.path.isfile(caminho):
        return None
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


def funcoes(texto):
    """Mapa nome -> corpo em texto, para inspecionar cada def."""
    try:
        arvore = ast.parse(texto)
    except SyntaxError as exc:
        problema(f"erro de sintaxe: {exc}")
        return {}

    mapa = {}
    for no in ast.walk(arvore):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            mapa.setdefault(no.name, []).append(
                ast.get_source_segment(texto, no) or ""
            )
    return mapa


# --- match.py ---
texto = ler(os.path.join("scenes", "match.py"))
if texto is None:
    problema("scenes/match.py nao encontrado")
else:
    defs = funcoes(texto)

    if "self.area = pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)" in texto:
        ok("match.py: area presa em Settings.WIDTH/HEIGHT")
    elif "game.screen.get_rect()" in texto:
        problema("match.py: self.area vem de game.screen.get_rect()")
        info("Com tela cheia area = monitor e a quadra fica menor.")
        info("Troque por pygame.Rect(0, 0, Settings.WIDTH, Settings.HEIGHT)")
        info("na def MatchScene.__init__.")
    else:
        aviso("match.py: nao identifiquei como a area e criada")

    corpo = " ".join(defs.get("reset_ball_set", []))
    if "nova.reset(direction)" in corpo:
        ok("match.py: reset_ball_set repassa direction e chama reset()")
    else:
        problema("match.py: reset_ball_set sem nova.reset(direction)")
        info("Sem isso a bola nao recebe direcao de lancamento.")

    if "aplicar_angulo_inicial" in defs:
        ok("match.py: aplicar_angulo_inicial existe")
    else:
        problema("match.py: falta a def aplicar_angulo_inicial")
        info("Sem ela a bola pode sair reta na horizontal e a IA nao")
        info("tem alvo para perseguir.")

    corpo = " ".join(defs.get("hit_paddles", []))
    if "minimo" in corpo and "radians" in corpo:
        ok("match.py: hit_paddles tem angulo minimo no rebote")
    else:
        problema("match.py: hit_paddles sem angulo minimo")
        info("Rebote no centro devolve a bola na horizontal.")

    if "apply_shop_bonuses" in defs:
        ok("match.py: apply_shop_bonuses existe")
    else:
        problema("match.py: falta apply_shop_bonuses")


# --- paddle.py ---
texto = ler(os.path.join("entities", "paddle.py"))
if texto is None:
    problema("entities/paddle.py nao encontrado")
else:
    defs = funcoes(texto)

    if "_apply" in defs:
        ok("paddle.py: _apply existe")
    else:
        problema("paddle.py: falta Paddle._apply")
        info("E o clamp que trabalha no _y sem perder a fracao.")

    corpo = " ".join(defs.get("_clamp", []))
    if "_apply" in corpo:
        ok("paddle.py: _clamp delega para _apply")
    elif "float(self.rect.centery)" in corpo:
        problema("paddle.py: _clamp apaga a fracao do movimento")
        info("A linha self._y = float(self.rect.centery) zera o acumulador")
        info("a cada frame. Troque o corpo de _clamp por self._apply(area).")
    else:
        aviso("paddle.py: _clamp com corpo nao reconhecido")

    corpo = " ".join(defs.get("update", []))
    if "max(" in corpo and ("0.1" in corpo or "PASSO" in corpo):
        ok("paddle.py: AIPaddle.update tem piso de passo")
    else:
        aviso("paddle.py: nao confirmei o piso de passo na IA")
        info("Sem piso, reacao baixa gera passo < 0.5 px e o round")
        info("do rect engole o movimento.")

    corpo = " ".join(defs.get("_target_y", []))
    if "return None" in corpo or "alvo is None" in corpo:
        ok("paddle.py: _target_y distingue 'sem ameaca'")
    else:
        aviso("paddle.py: _target_y devolve area.centery como alvo")
        info("Isso faz a IA achar que ja esta no lugar certo.")

    if "set_color" in defs:
        ok("paddle.py: set_color existe")
    else:
        problema("paddle.py: falta set_color")
        info("apply_shop_bonuses usa hasattr e falha em silencio.")


# --- game.py ---
texto = ler("game.py")
if texto is None:
    problema("game.py nao encontrado")
else:
    if "pygame.Surface((Settings.WIDTH, Settings.HEIGHT))" in texto:
        ok("game.py: screen e um Surface fixo")
    else:
        problema("game.py: screen nao parece ser um Surface fixo")
        info("Se screen vier de display.set_mode, a tela cheia muda")
        info("o tamanho do desenho e da fisica ao mesmo tempo.")

    defs = funcoes(texto)
    if "present" in defs:
        ok("game.py: present() existe")
    else:
        problema("game.py: falta present()")

    if "self.running = True" in texto:
        ok("game.py: running inicializado")
    else:
        problema("game.py: nenhum self.running = True (AttributeError no run)")
        info("Acrescente a primeira linha de def run.")

    if "load_game" in texto:
        ok("game.py: chama load_game")
    else:
        aviso("game.py: nao chama load_game (progresso nao e restaurado)")

    if "save_progress" in defs:
        ok("game.py: save_progress existe")
    else:
        problema("game.py: falta save_progress")


# ---------------------------------------------------------------------
# [3] Geometria em tempo de execucao
# ---------------------------------------------------------------------
titulo("[3] Geometria da quadra")

try:
    import config as config_mod
    import savegame as save_mod

    SAVE_TESTE = "_diag_savegame.json"
    CONFIG_TESTE = "_diag_config.json"
    save_mod.SAVE_NAME = SAVE_TESTE
    if hasattr(config_mod, "config_path"):
        config_mod.CONFIG_NAME = CONFIG_TESTE
    ISOLADO = True
except Exception as exc:
    aviso(f"isolamento indisponivel ({type(exc).__name__}): o save real pode ser lido")
    ISOLADO = False

try:
    from game import Game
    from settings import Settings

    base = Settings.DIFFICULTIES[1][1]
    game = Game()
    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    cena = game.scene
    cena.press_start()

    info(f"Settings     = {Settings.WIDTH} x {Settings.HEIGHT}")
    info(f"screen       = {tuple(game.screen.get_size())}")
    if getattr(game, "window", None) is not None:
        info(f"window       = {tuple(game.window.get_size())}")
    info(f"area         = {tuple(cena.area.size)}")
    info(f"raquete esq  = x {cena.left.rect.left}..{cena.left.rect.right}")
    info(f"raquete dir  = x {cena.right.rect.left}..{cena.right.rect.right}")

    if tuple(cena.area.size) != (Settings.WIDTH, Settings.HEIGHT):
        problema("a area da partida nao bate com Settings")
        info("E a causa do desenho pequeno com a bola passeando longe.")
        info("Corrija MatchScene.__init__ em scenes/match.py.")
    else:
        ok("area da partida igual a Settings")

    if cena.right.rect.right > cena.area.right:
        problema("a raquete direita cai fora da area")
        info("A raquete usa Settings.WIDTH; a bola usa area.right.")
        info("Em tela cheia a bola passa por dentro da raquete.")
    else:
        ok("raquete direita dentro da area")

    if tuple(game.screen.get_size()) != (Settings.WIDTH, Settings.HEIGHT):
        problema("screen mudou de tamanho (tela cheia mexe no desenho)")
        info("screen deve ser pygame.Surface fixo; so window muda.")
    else:
        ok("screen fixo em Settings.WIDTH/HEIGHT")
except Exception as exc:
    problema(f"nao consegui montar a partida: {type(exc).__name__}: {exc}")
    traceback.print_exc()
    print("\nSem a partida o diagnostico de geometria para aqui.")
    sys.exit(1)


# ---------------------------------------------------------------------
# [4] Lancamento da bola
# ---------------------------------------------------------------------
titulo("[4] Lancamento da bola")

bola = cena.balls[0]
info(f"quantidade de bolas = {len(cena.balls)}")
info(f"posicao             = ({bola.pos.x:.0f}, {bola.pos.y:.0f})")
info(f"velocidade          = ({bola.velocity.x:.1f}, {bola.velocity.y:.1f})")
info(f"velocidade total    = {bola.velocity.length():.1f} px/s")

if abs(bola.velocity.y) < 1.0:
    problema("a bola sai reta na horizontal (vy = 0)")
    info("Sem componente vertical a IA nunca precisa se mexer.")
    info("Corrija reset_ball_set / aplicar_angulo_inicial em scenes/match.py.")
else:
    ok(f"bola sai em diagonal (vy = {bola.velocity.y:.1f})")

if bola.velocity.length() < 1.0:
    problema("a bola nasce parada")
    info("reset_ball_set precisa chamar nova.reset(direction).")


# ---------------------------------------------------------------------
# [5] A IA em 8 segundos
# ---------------------------------------------------------------------
titulo("[5] A IA em 8 segundos")

ia = cena.right
info(f"speed     = {ia.speed:g}")
info(f"reaction  = {ia.reaction:g}")
info(f"tolerance = {ia.tolerance:g}")
info(f"posicao y = {ia.rect.centery}")
info("")

if ia.speed <= 0:
    problema("ia.speed <= 0: a raquete nunca anda")
    info("Confira LEVEL_AI_SPEED_* no settings.py e level_config em levels.py.")

print("     t   bola x   bola y       vx       vy     alvo    IA y")
print("  " + "-" * 58)

y_inicial = ia.rect.centery
ys = {y_inicial}
alvos = set()
bola_max_x = bola.pos.x
bola_min_x = bola.pos.x
vy_max = abs(bola.velocity.y)

try:
    from pygame.math import Vector2  # noqa: F401

    for passo in range(16):
        for _ in range(Settings.FPS // 2):
            cena.update(1 / Settings.FPS)
            for b in cena.balls:
                bola_max_x = max(bola_max_x, b.pos.x)
                bola_min_x = min(bola_min_x, b.pos.x)
                vy_max = max(vy_max, abs(b.velocity.y))

        atual = cena.balls[0]
        alvo = ia._target_y(cena.area)
        alvos.add(None if alvo is None else round(alvo))
        ys.add(ia.rect.centery)

        print(
            f"  {passo * 0.5:5.1f}  {atual.pos.x:7.0f}  {atual.pos.y:7.0f}"
            f"  {atual.velocity.x:7.1f}  {atual.velocity.y:7.1f}"
            f"  {fmt(alvo)}  {ia.rect.centery:5d}"
        )
except Exception as exc:
    problema(f"a simulacao quebrou: {type(exc).__name__}: {exc}")
    traceback.print_exc()

print("")
info(f"IA variou {len(ys) - 1} posicao(oes) de y")
info(f"alvos distintos = {len(alvos)}")
info(f"bola x de {bola_min_x:.0f} ate {bola_max_x:.0f}")
info(f"maior |vy| visto = {vy_max:.1f}")
info(f"raquete direita em x = {ia.rect.left}..{ia.rect.right}")

if len(ys) <= 1:
    problema("a IA nao mudou de posicao em 8 segundos")
    if len(alvos) <= 1:
        info("O alvo nunca variou: ou a bola fica horizontal, ou nao")
        info("vem para o lado dela. Veja a secao [4] e a coluna vy acima.")
    else:
        info("O alvo variou e ela nao acompanhou: o defeito esta no")
        info("movimento. Corrija Paddle._clamp e Paddle._apply em")
        info("entities/paddle.py.")
else:
    ok("a IA se moveu")

if bola_max_x > ia.rect.right + 5:
    problema(f"a bola passou a direita da raquete (x={bola_max_x:.0f})")
    info("Raquete e bola estao em sistemas de coordenadas diferentes.")
    info("Corrija a area em MatchScene.__init__.")

if vy_max < 1.0:
    problema("em 8 segundos a bola nunca teve componente vertical")
    info("Isso prende o alvo da IA no centro da quadra.")


# ---------------------------------------------------------------------
# [6] Veredito
# ---------------------------------------------------------------------
titulo("[6] Veredito")

if not PROBLEMAS:
    print("  Nenhum problema encontrado.")
    print("  Geometria, lancamento e movimento da IA estao coerentes.")
else:
    print(f"  {len(PROBLEMAS)} problema(s):")
    for item in PROBLEMAS:
        print(f"    - {item}")
    print("")
    print("  Ordem sugerida de correcao:")
    print("    1. game.py        -> screen fixo, present(), self.running")
    print("    2. scenes/match.py-> self.area, reset_ball_set, angulo minimo")
    print("    3. entities/paddle.py -> _apply, _clamp, piso de passo na IA")

if AVISOS:
    print(f"\n  {len(AVISOS)} aviso(s):")
    for item in AVISOS:
        print(f"    - {item}")

# ---------------------------------------------------------------------
# Limpeza
# ---------------------------------------------------------------------
if ISOLADO:
    for nome in (SAVE_TESTE, CONFIG_TESTE, SAVE_TESTE + ".tmp", CONFIG_TESTE + ".tmp"):
        if os.path.isfile(nome):
            try:
                os.remove(nome)
            except OSError:
                pass
    save_mod.SAVE_NAME = "savegame.json"
    config_mod.CONFIG_NAME = "config.json"

print("\nFim do diagnostico.")