# ui/hud.py
import pygame
from typing import Optional, Tuple
from config import Colors

class HUDRenderer:
    """
    Painel de informações à esquerda:
    - Título e subtítulo
    - Seções: Ângulos Atuais, Posição Atual, Posição Alvo, Status, Controles, Especificações
    - Borda do painel
    """
    def __init__(self, font: pygame.font.Font, small_font: pygame.font.Font, colors: Colors = Colors()):
        self.font = font
        self.small_font = small_font
        self.colors = colors

    def _section_title(self, surface: pygame.Surface, text: str, x: int, y: int, color) -> int:
        surf = self.font.render(text, True, color)
        surface.blit(surf, (x, y))
        return y + surf.get_height() + 8

    def _line(self, surface: pygame.Surface, text: str, x: int, y: int, color) -> int:
        surf = self.small_font.render(text, True, color)
        surface.blit(surf, (x, y))
        return y + surf.get_height() + 6

    def draw(
        self,
        surface: pygame.Surface,
        panel_rect: pygame.Rect,
        alpha_deg: float,
        beta_deg: float,
        ee_pos_cm: Tuple[float, float],
        target_xy: Optional[Tuple[float, float]],
        elbow_pref: str,
        workspace_ok: bool,
        limits_ok: bool,
        is_moving: bool,
        l1_cm: float,
        l2_cm: float,
        reach_min_cm: float,
        reach_max_cm: float,
        px_per_cm: float,
        grid_range_cm: float,
        speeds_cm_s: Tuple[float, float, float]
    ) -> None:
        # Fundo + borda
        pygame.draw.rect(surface, self.colors.PANEL_BG, panel_rect)
        pygame.draw.rect(surface, self.colors.PANEL_BORDER, panel_rect, 2)

        x = panel_rect.left + 10
        y = panel_rect.top + 12

        # Título e subtítulo
        title = self.font.render("Controle do Braço", True, self.colors.TEXT)
        title_rect = title.get_rect(x=x, y=y)
        surface.blit(title, title_rect)
        y = title_rect.bottom + 2
        subtitle = self.small_font.render("Robótico 2DOF", True, self.colors.TEXT)
        surface.blit(subtitle, (x, y))
        y += subtitle.get_height() + 10

        # Ângulos Atuais (sem decimais)
        y = self._section_title(surface, "Ângulos Atuais", x, y, self.colors.SECTION_ANGLES)
        y = self._line(surface, f"Alpha (Base): {alpha_deg:4.0f}°", x, y, self.colors.TEXT)
        y = self._line(surface, f"Beta  (Cotovelo): {beta_deg:4.0f}°", x, y, self.colors.TEXT)
        y += 6

        # Posição Atual (EE)
        x2, y2 = ee_pos_cm
        y = self._section_title(surface, "Posição Atual", x, y, self.colors.SECTION_POS)
        y = self._line(surface, f"X: {x2:6.2f} cm", x, y, self.colors.TEXT)
        y = self._line(surface, f"Y: {y2:6.2f} cm", x, y, self.colors.TEXT)
        y += 6

        # Posição Alvo
        y = self._section_title(surface, "Posição Alvo", x, y, self.colors.SECTION_TARGET)
        if target_xy is not None:
            tx, ty = target_xy
            y = self._line(surface, f"X: {tx:6.2f} cm", x, y, self.colors.SECTION_TARGET)
            y = self._line(surface, f"Y: {ty:6.2f} cm", x, y, self.colors.SECTION_TARGET)
        else:
            y = self._line(surface, "Alvo: (nenhum)", x, y, self.colors.TEXT)
        y += 6

        # Status
        y = self._section_title(surface, "Status", x, y, self.colors.SECTION_STATUS)
        status_text = "Movendo..." if is_moving else "Parado"
        status_col = self.colors.SECTION_STATUS if is_moving else self.colors.SECTION_POS
        y = self._line(surface, status_text, x, y, status_col)
        y = self._line(surface, f"IK: cotovelo={elbow_pref}", x, y, self.colors.TEXT)
        if not workspace_ok:
            y = self._line(surface, "Aviso: alvo fora do workspace geométrico.", x, y, self.colors.REACH_WARN)
        if not limits_ok:
            y = self._line(surface, "Aviso: fora dos limites de junta (saturado).", x, y, self.colors.LIMIT_WARN)
        y += 6

        # Controles
        base_speed, fast_speed, slow_speed = speeds_cm_s
        y = self._section_title(surface, "Controles", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, "Clique no grid: definir alvo", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, "Setas: mover alvo (contínuo)", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, f"Shift: rápido ({fast_speed:.0f} cm/s)", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, f"Ctrl: preciso ({slow_speed:.0f} cm/s)", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, "TAB: alternar cotovelo (up/down)", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, "G: alternar grade | H: home | R: limpar alvo", x, y, self.colors.SECTION_CONTROLS)
        y = self._line(surface, "ESC: sair", x, y, self.colors.SECTION_CONTROLS)
        y += 6

        # Especificações
        y = self._section_title(surface, "Especificações", x, y, self.colors.SECTION_SPECS)
        y = self._line(surface, f"Elo Alpha: {l1_cm:.2f} cm", x, y, self.colors.SECTION_SPECS)
        y = self._line(surface, f"Elo Beta:  {l2_cm:.2f} cm", x, y, self.colors.SECTION_SPECS)
        y = self._line(surface, f"Alcance: {reach_min_cm:.1f}–{reach_max_cm:.1f} cm", x, y, self.colors.SECTION_SPECS)
        y = self._line(surface, f"Servos: ±135°", x, y, self.colors.SECTION_SPECS)
        y = self._line(surface, f"Grid: [-{grid_range_cm}, +{grid_range_cm}] cm", x, y, self.colors.SECTION_SPECS)
        y = self._line(surface, f"Escala: {px_per_cm:.2f} px/cm", x, y, self.colors.SECTION_SPECS)