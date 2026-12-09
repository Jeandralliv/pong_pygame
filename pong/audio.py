"""Sons gerados por sintese: nenhum arquivo de audio necessario."""

import array
import math
import random

import pygame

SAMPLE_RATE = 44100


def _rng(seed):
    return random.Random(seed)


def _blip(freq_a, freq_b, rugosidade=0.0, decaimento=4.0, seed=1):
    """Tom que desliza de freq_a para freq_b, com envelope e ruido opcional."""
    ruido = _rng(seed)

    def gerar(t, total):
        p = t / total
        freq = freq_a + (freq_b - freq_a) * p
        # integral aproximada da frequencia para manter a fase coerente
        fase = 2 * math.pi * (freq_a * t + (freq_b - freq_a) * t * p / 2)
        env = math.exp(-decaimento * p)
        valor = math.sin(fase) * env
        if rugosidade:
            valor += (ruido.random() * 2 - 1) * rugosidade * env
        return valor

    return gerar


def _dois_toques(freq_1, freq_2, decaimento=6.0):
    def gerar(t, total):
        metade = total / 2
        freq = freq_1 if t < metade else freq_2
        env = math.exp(-decaimento * (t / total))
        return math.sin(2 * math.pi * freq * t) * env

    return gerar


def _build(funcao, duracao):
    total = max(1, int(SAMPLE_RATE * duracao))
    dados = array.array("h")
    for i in range(total):
        t = i / SAMPLE_RATE
        valor = funcao(t, total)
        amostra = int(max(-1.0, min(1.0, valor)) * 32000)
        dados.append(amostra)
        dados.append(amostra)
    return pygame.mixer.Sound(buffer=dados.tobytes())


class Audio:
    """Banco de sons. Se o mixer nao abrir, tudo vira no-op silencioso."""

    def __init__(self, volume=0.7):
        if pygame.mixer.get_init() is None:
            try:
                pygame.mixer.init(44100, -16, 2, 512)
            except pygame.error:
                pass

        self.ok = pygame.mixer.get_init() is not None
        self.sounds = {}
        self.volume = 0.0

        if self.ok:
            pygame.mixer.set_num_channels(16)
            self._build_all()

        self.set_volume(volume)
        
    def _build_all(self):
        receitas = {
            # raquete: tom medio, curto, levemente aspero
            "paddle": (_blip(560, 420, rugosidade=0.15, decaimento=4.5, seed=7), 0.09),
            # bloco: grave e sujo, bem diferente da raquete
            "block": (_blip(240, 150, rugosidade=0.45, decaimento=5.5, seed=11), 0.07),
            # parede, quina e losango
            "wall": (_blip(380, 300, rugosidade=0.20, decaimento=6.5, seed=13), 0.05),
            # gol: descida longa
            "goal": (_blip(420, 150, rugosidade=0.0, decaimento=2.2, seed=17), 0.32),
            # moeda, upgrade, compra
            "coin": (_dois_toques(880, 1320, decaimento=5.0), 0.16),
            # super ativado: subida
            "super": (_blip(200, 880, rugosidade=0.10, decaimento=1.6, seed=19), 0.38),
            # navegacao de menu
            "ui": (_blip(700, 700, rugosidade=0.0, decaimento=8.0, seed=23), 0.04),
        }
        for nome, (funcao, duracao) in receitas.items():
            try:
                self.sounds[nome] = _build(funcao, duracao)
            except pygame.error:
                self.ok = False
                self.sounds = {}
                return

    def set_volume(self, valor):
        self.volume = max(0.0, min(1.0, float(valor)))
        for som in self.sounds.values():
            som.set_volume(self.volume)

    def play(self, nome):
        if not self.ok or self.volume <= 0.0:
            return
        som = self.sounds.get(nome)
        if som is not None:
            som.play()