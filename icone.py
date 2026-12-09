"""criar_icone.py — gera pong.ico com a identidade do jogo."""
import pygame

pygame.init()
pygame.display.set_mode((1, 1))

TAM = 256
tela = pygame.Surface((TAM, TAM))
tela.fill((18, 20, 28))              # fundo escuro

# linha central tracejada
for y in range(0, TAM, 32):
    pygame.draw.rect(tela, (60, 65, 80), (TAM // 2 - 3, y + 4, 6, 18))

# raquetes
pygame.draw.rect(tela, (240, 240, 240), (26, 88, 16, 80), border_radius=5)
pygame.draw.rect(tela, (240, 240, 240), (TAM - 42, 88, 16, 80), border_radius=5)

# bola
pygame.draw.circle(tela, (120, 220, 255), (TAM // 2, TAM // 2), 16)

pygame.image.save(tela, "_icone_base.png")
pygame.quit()

from PIL import Image

img = Image.open("_icone_base.png").convert("RGBA")
tamanhos = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
img.save("pong.ico", sizes=tamanhos)

import os
os.remove("_icone_base.png")
print("pong.ico criado")