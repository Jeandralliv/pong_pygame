"""Ponto de entrada do jogo. Rodar com: python main.py"""

import pygame

from game import Game


def main():
    # pre_init define o formato do mixer ANTES de inicializar o pygame
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()

    jogo = Game()
    jogo.run()


if __name__ == "__main__":
    main()