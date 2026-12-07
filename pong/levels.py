"""Progressao de fases: fase -> adversario, quinas, losango e bola."""

from dataclasses import dataclass

from settings import Settings


@dataclass(frozen=True)
class LevelConfig:
    number: int
    ai_speed: float
    ai_reaction: float
    corner: int
    diamond: int
    ball_speed: float


def level_config(number, base_speed, base_reaction):
    """Fase 1 = base escolhida no menu. Cada fase soma um degrau."""
    numero = max(1, number)
    passos = numero - 1

    corner = min(Settings.LEVEL_CORNER_STEP * passos, Settings.LEVEL_CORNER_MAX)

    if numero >= Settings.LEVEL_DIAMOND_START_PHASE:
        estreia = numero - Settings.LEVEL_DIAMOND_START_PHASE
        diamond = min(
            Settings.LEVEL_DIAMOND_BASE + Settings.LEVEL_DIAMOND_STEP * estreia,
            Settings.LEVEL_DIAMOND_MAX,
        )
    else:
        diamond = 0

    return LevelConfig(
        number=numero,
        ai_speed=min(
            base_speed + Settings.LEVEL_AI_SPEED_STEP * passos,
            Settings.LEVEL_AI_SPEED_MAX,
        ),
        ai_reaction=min(
            base_reaction + Settings.LEVEL_AI_REACTION_STEP * passos,
            Settings.LEVEL_AI_REACTION_MAX,
        ),
        corner=corner,
        diamond=diamond,
        ball_speed=min(
            Settings.BALL_SPEED + Settings.LEVEL_BALL_SPEED_STEP * passos,
            Settings.LEVEL_BALL_SPEED_MAX,
        ),
    )