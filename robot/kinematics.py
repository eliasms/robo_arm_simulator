# robot/kinematics.py
import math
from typing import Optional, Tuple

def forward_kinematics_2r(
    l1: float, l2: float, theta1_rad: float, theta2_rad: float
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """
    Cinemática direta 2R planar.
    Retorna ((x1,y1), (x2,y2)) em cm.
    theta1 = alfa (em rad) relativo ao eixo x
    theta2 = beta (em rad) relativo ao elo 1
    """
    x1 = l1 * math.cos(theta1_rad)
    y1 = l1 * math.sin(theta1_rad)
    x2 = x1 + l2 * math.cos(theta1_rad + theta2_rad)
    y2 = y1 + l2 * math.sin(theta1_rad + theta2_rad)
    return (x1, y1), (x2, y2)

def inverse_kinematics_2r(
    l1: float, l2: float, x: float, y: float
) -> Optional[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """
    Cinemática inversa 2R planar (soluções fechadas).
    Retorna ((theta1_up, theta2_up), (theta1_down, theta2_down)) em rad se alcançável,
    caso contrário retorna None (fora do workspace geométrico).
    """
    r2 = x * x + y * y
    min_r = abs(l1 - l2)
    max_r = l1 + l2
    r = math.sqrt(r2)
    if not (min_r - 1e-9 <= r <= max_r + 1e-9):
        return None

    c2 = (r2 - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
    c2 = max(-1.0, min(1.0, c2))
    s2_abs = math.sqrt(max(0.0, 1.0 - c2 * c2))

    theta2_up = math.atan2(+s2_abs, c2)
    theta2_dn = math.atan2(-s2_abs, c2)

    def theta1_for(theta2: float) -> float:
        k1 = l1 + l2 * math.cos(theta2)
        k2 = l2 * math.sin(theta2)
        return math.atan2(y, x) - math.atan2(k2, k1)

    theta1_up = theta1_for(theta2_up)
    theta1_dn = theta1_for(theta2_dn)

    return (theta1_up, theta2_up), (theta1_dn, theta2_dn)

def clamp_radius_to_workspace(l1: float, l2: float, x: float, y: float) -> Tuple[float, float]:
    """
    Se (x,y) está fora do anel [|l1-l2|, l1+l2], clampa radialmente ao limite mais próximo.
    Retorna (x', y') em cm.
    """
    r = math.hypot(x, y)
    min_r = abs(l1 - l2)
    max_r = l1 + l2
    if r < 1e-9:
        return min_r, 0.0
    if r < min_r:
        scale = min_r / r
        return x * scale, y * scale
    if r > max_r:
        scale = max_r / r
        return x * scale, y * scale
    return x, y

def deg2rad(d: float) -> float:
    return d * math.pi / 180.0

def rad2deg(r: float) -> float:
    return r * 180.0 / math.pi

def normalize_deg(angle: float) -> float:
    """
    Normaliza para (-180, 180]
    """
    a = (angle + 180.0) % 360.0 - 180.0
    return a