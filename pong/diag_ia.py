"""Diagnostico da raquete do computador.

Rode de dentro da pasta pong:   python diag_ia.py
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from entities.paddle import AIPaddle
from game import Game
from settings import Settings


def main():
    game = Game()
    base = Settings.DIFFICULTIES[1][1]

    game.start_match(
        mode="solo", difficulty=base, difficulty_name="Medio", phase=1
    )
    cena = game.scene
    cena.press_start()

    cpu = cena.right

    print("--- configuracao ---")
    print("tipo da raquete direita :", type(cpu).__name__)
    print("modo da partida         :", cena.mode)
    print("fase                    :", cena.phase)
    print("ai_speed / ai_reaction  :", cena.level.ai_speed, cena.level.ai_reaction)

    if not isinstance(cpu, AIPaddle):
        print("\nPROBLEMA 1: a raquete direita nao e AIPaddle.")
        print("O modo 'solo' nao chegou na MatchScene.")
        print("Confira menu.confirm() e VictoryScene.confirm():")
        print("  self.game.start_match(mode='solo', ...)")
        return

    print("speed / reaction / tol  :", cpu.speed, cpu.reaction, cpu.tolerance)
    print("cpu.balls is cena.balls :", cpu.balls is cena.balls)
    print("bolas vistas pela IA    :", len(cpu.balls))

    y_inicio = cpu.rect.centery
    ultimo_y = y_inicio
    frames_movendo = 0
    frames_bola_indo = 0
    maior_salto = 0

    for _ in range(600):
        cena.update(1 / Settings.FPS)

        if any(b.velocity.x > 0 for b in cena.balls):
            frames_bola_indo += 1

        salto = abs(cpu.rect.centery - ultimo_y)
        maior_salto = max(maior_salto, salto)
        if salto > 0:
            frames_movendo += 1
        ultimo_y = cpu.rect.centery

    print("\n--- 600 frames simulados ---")
    print("frames com bola indo para a CPU :", frames_bola_indo)
    print("frames em que a CPU se moveu    :", frames_movendo)
    print("maior deslocamento por frame    :", maior_salto)
    print("y inicial / y final             :", y_inicio, cpu.rect.centery)
    print("estado da partida               :", cena.state)
    print("placar                          :", cena.score.left, "x", cena.score.right)

    print("\n--- conclusao ---")
    if cpu.balls is not cena.balls:
        print("PROBLEMA 2: a IA guarda uma lista ANTIGA de bolas.")
        print("A MatchScene trocou a lista em vez de limpar e reusar.")
        print("Corrija reset_ball_set() para usar clear() + append().")
    elif frames_movendo == 0:
        print("PROBLEMA 3: a IA nunca recebeu movimento.")
        print("Verifique speed/reaction da dificuldade escolhida.")
    elif frames_bola_indo == 0:
        print("PROBLEMA 4: nenhuma bola foi na direcao da CPU.")
        print("A bola pode estar presa ou o saque esta sempre para a esquerda.")
    else:
        print("A IA se moveu. Se em jogo parece parada, o problema e")
        print("de reacao: aumente o ai_reaction ou baixe o tolerance.")


if __name__ == "__main__":
    main()