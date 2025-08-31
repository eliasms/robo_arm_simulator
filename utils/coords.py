# utils/coords.py
from typing import Tuple

class CoordTransformer:
    """
    Converte coordenadas do mundo (cm, y para cima) para tela (px, y para baixo).
    Considera a origem do mundo no centro da viewport (width x height),
    e aplica um offset (ox, oy) para posicionar a viewport na tela principal.
    """
    def __init__(self, width: int, height: int, px_per_cm: float, offset_x: int = 0, offset_y: int = 0):
        self.width = width
        self.height = height
        self.cx = width // 2
        self.cy = height // 2
        self.px_per_cm = px_per_cm
        self.offset_x = offset_x
        self.offset_y = offset_y

    def world_to_screen(self, x_cm: float, y_cm: float) -> Tuple[int, int]:
        sx_local = int(round(self.cx + x_cm * self.px_per_cm))
        sy_local = int(round(self.cy - y_cm * self.px_per_cm))
        return self.offset_x + sx_local, self.offset_y + sy_local

    def screen_to_world(self, sx: int, sy: int) -> Tuple[float, float]:
        sx_local = sx - self.offset_x
        sy_local = sy - self.offset_y
        x_cm = (sx_local - self.cx) / self.px_per_cm
        y_cm = (self.cy - sy_local) / self.px_per_cm
        return x_cm, y_cm