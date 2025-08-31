# ui/grid.py
import pygame
from typing import Optional

from config import Colors, GRID_MAJOR_EVERY_CM, GRID_RANGE_CM, TICK_LABEL_EVERY_CM

class GridRenderer:
    """
    Renderiza uma grade cartesiana centrada na viewport com:
    - Espaçamento de 1 cm entre linhas
    - Range fixo [-GRID_RANGE_CM, +GRID_RANGE_CM] em ambos os eixos
    - Eixos X/Y destacados
    - Rótulos nos eixos a cada TICK_LABEL_EVERY_CM
    Desenha apenas dentro do retângulo do grid (grid_rect).
    """
    def __init__(self, colors: Colors = Colors(), font: Optional[pygame.font.Font] = None):
        self.colors = colors
        self.font = font

    def draw(self, surface: pygame.Surface, coord, grid_rect: pygame.Rect) -> None:
        # Fundo do grid
        pygame.draw.rect(surface, self.colors.GRID_BG, grid_rect)

        # Clipping para não desenhar sobre o painel
        prev_clip = surface.get_clip()
        surface.set_clip(grid_rect)

        # Range fixo
        min_cm = -GRID_RANGE_CM
        max_cm = +GRID_RANGE_CM

        # Linhas verticais (x constante)
        x_cm = min_cm
        while x_cm <= max_cm:
            sx, _ = coord.world_to_screen(x_cm, 0)
            color = self.colors.GRID_MAJOR if (x_cm % GRID_MAJOR_EVERY_CM == 0) else self.colors.GRID_MINOR
            pygame.draw.line(surface, color, (sx, grid_rect.top), (sx, grid_rect.bottom), 1)
            x_cm += 1

        # Linhas horizontais (y constante)
        y_cm = min_cm
        while y_cm <= max_cm:
            _, sy = coord.world_to_screen(0, y_cm)
            color = self.colors.GRID_MAJOR if (y_cm % GRID_MAJOR_EVERY_CM == 0) else self.colors.GRID_MINOR
            pygame.draw.line(surface, color, (grid_rect.left, sy), (grid_rect.right, sy), 1)
            y_cm += 1

        # Eixos X (y=0) e Y (x=0)
        sx0, sy0 = coord.world_to_screen(0, 0)
        pygame.draw.line(surface, self.colors.AXIS_X, (grid_rect.left, sy0), (grid_rect.right, sy0), 2)
        pygame.draw.line(surface, self.colors.AXIS_Y, (sx0, grid_rect.top), (sx0, grid_rect.bottom), 2)

        # Rótulos dos eixos (a cada 5 cm)
        if self.font is not None:
            # Rótulos em X ao longo do eixo X (y=0)
            x_tick = min_cm
            while x_tick <= max_cm:
                if x_tick % TICK_LABEL_EVERY_CM == 0:
                    sx, sy = coord.world_to_screen(x_tick, 0)
                    label = f"{int(x_tick)}"
                    text_surf = self.font.render(label, True, self.colors.TEXT)
                    tw, th = text_surf.get_size()
                    surface.blit(text_surf, (sx - tw // 2, sy + 6))
                x_tick += 1

            # Rótulos em Y ao longo do eixo Y (x=0)
            y_tick = min_cm
            while y_tick <= max_cm:
                if y_tick % TICK_LABEL_EVERY_CM == 0:
                    sx, sy = coord.world_to_screen(0, y_tick)
                    label = f"{int(y_tick)}"
                    text_surf = self.font.render(label, True, self.colors.TEXT)
                    tw, th = text_surf.get_size()
                    surface.blit(text_surf, (sx - tw - 8, sy - th // 2))
                y_tick += 1

        # Restaura clip
        surface.set_clip(prev_clip)

        # Borda do grid
        pygame.draw.rect(surface, self.colors.GRID_BORDER, grid_rect, 2)