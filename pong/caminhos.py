"""caminhos.py — onde ficam os arquivos que o jogo grava.

No desenvolvimento, ao lado do projeto.
No .exe, ao lado do executavel (nunca na pasta temporaria).
"""

import os
import sys


def pasta_app():
    """Pasta gravavel: ao lado do .exe quando empacotado."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def pasta_recursos():
    """Pasta somente leitura: imagens e sons empacotados com o jogo."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", pasta_app())
    return os.path.dirname(os.path.abspath(__file__))