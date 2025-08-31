# config.py
from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class Colors:
    # Fundos
    BACKGROUND: Tuple[int, int, int] = (20, 22, 26)   # fallback
    GRID_BG: Tuple[int, int, int] = (20, 22, 26)
    PANEL_BG: Tuple[int, int, int] = (250, 250, 250)  # painel claro
    PANEL_BORDER: Tuple[int, int, int] = (0, 0, 0)

    # Grid
    GRID_MAJOR: Tuple[int, int, int] = (60, 65, 75)
    GRID_MINOR: Tuple[int, int, int] = (40, 45, 55)
    AXIS_X: Tuple[int, int, int] = (220, 80, 80)
    AXIS_Y: Tuple[int, int, int] = (80, 180, 120)
    GRID_BORDER: Tuple[int, int, int] = (0, 0, 0)

    # Braço
    ARM: Tuple[int, int, int] = (80, 180, 230)
    JOINT: Tuple[int, int, int] = (40, 40, 40)
    TARGET: Tuple[int, int, int] = (255, 200, 50)
    TRAIL: Tuple[int, int, int] = (255, 160, 60)

    # Texto/Seções do painel
    TEXT: Tuple[int, int, int] = (0, 0, 0)
    SECTION_ANGLES: Tuple[int, int, int] = (50, 100, 200)   # Azul
    SECTION_POS: Tuple[int, int, int] = (40, 150, 40)       # Verde
    SECTION_TARGET: Tuple[int, int, int] = (200, 60, 60)    # Vermelho
    SECTION_STATUS: Tuple[int, int, int] = (220, 140, 0)    # Laranja
    SECTION_CONTROLS: Tuple[int, int, int] = (64, 64, 64)   # Cinza escuro
    SECTION_SPECS: Tuple[int, int, int] = (100, 100, 100)   # Cinza
    LIMIT_WARN: Tuple[int, int, int] = (255, 120, 120)
    REACH_WARN: Tuple[int, int, int] = (255, 180, 80)

# Comprimentos dos elos em cm (fornecidos)
LINK1_CM = 14.3
LINK2_CM = 12.76

# Limites dos servos (270°)
ALPHA_LIMIT_DEG = (-135.0, 135.0)  # junta 1
BETA_LIMIT_DEG = (-135.0, 135.0)   # junta 2 (ângulo relativo entre elos)

# Janela e loop
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 800
FPS = 60

# Aparência do grid
GRID_MAJOR_EVERY_CM = 5  # linha mais forte a cada 5 cm
SHOW_GRID_DEFAULT = True

# Lateral (painel)
SIDEBAR_WIDTH = 250

# Movimento do braço (juntas)
MAX_JOINT_SPEED_DEG_S = 180.0  # velocidade angular máxima (deg/s)
# Tolerância compatível com quantização inteira
EPS_DEG = 0.5

# Movimento do alvo (setas; cm/s)
TARGET_MOVE_SPEED_CM_S = 12.0
TARGET_MOVE_SPEED_FAST_CM_S = 28.0
TARGET_MOVE_SPEED_SLOW_CM_S = 4.0

# Grid: range fixo em cm
GRID_RANGE_CM = 30  # grid de -30 a +30 cm (eixos X e Y)
TICK_LABEL_EVERY_CM = 5  # rótulos nos eixos a cada 5 cm

# Fonte (HUD e rótulos do grid)
FONT_NAME = "consolas"
FONT_SIZE = 18
SMALL_FONT_SIZE = 16

# Rastro
TRAIL_MAX_POINTS = 10

# Quantização dos ângulos das juntas (em graus)
# 1.0 => apenas inteiros (como o servo real)
ANGLE_QUANTIZATION_DEG = 1.0