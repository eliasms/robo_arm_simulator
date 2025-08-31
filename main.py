# main.py
import sys
import math
from collections import deque
from typing import Optional, Tuple, Deque

import pygame

from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, Colors,
    LINK1_CM, LINK2_CM, SHOW_GRID_DEFAULT,
    SIDEBAR_WIDTH, FONT_NAME, FONT_SIZE, SMALL_FONT_SIZE,
    TARGET_MOVE_SPEED_CM_S, TARGET_MOVE_SPEED_FAST_CM_S, TARGET_MOVE_SPEED_SLOW_CM_S,
    GRID_RANGE_CM, TRAIL_MAX_POINTS
)
from utils.coords import CoordTransformer
from robot.arm import TwoLinkArm
from robot.kinematics import clamp_radius_to_workspace
from ui.grid import GridRenderer
from ui.hud import HUDRenderer

def main():
    pygame.init()
    pygame.display.set_caption("Simulador Braço Robótico 2DOF v2.0")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    colors = Colors()

    # Áreas da tela: painel à esquerda, grid à direita
    panel_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
    grid_rect = pygame.Rect(SIDEBAR_WIDTH, 0, WINDOW_WIDTH - SIDEBAR_WIDTH, WINDOW_HEIGHT)

    # Escala para caber [-GRID_RANGE_CM, +GRID_RANGE_CM] em ambos os eixos (60 cm no total)
    px_per_cm_fit_x = grid_rect.width / (2 * GRID_RANGE_CM)
    px_per_cm_fit_y = grid_rect.height / (2 * GRID_RANGE_CM)
    px_per_cm = min(px_per_cm_fit_x, px_per_cm_fit_y)

    # Transformador de coordenadas para o grid (viewport deslocada)
    coord = CoordTransformer(
        width=grid_rect.width,
        height=grid_rect.height,
        px_per_cm=px_per_cm,
        offset_x=grid_rect.left,
        offset_y=grid_rect.top
    )

    # UI
    font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)
    small_font = pygame.font.SysFont(FONT_NAME, SMALL_FONT_SIZE)
    hud = HUDRenderer(font, small_font, colors)
    grid = GridRenderer(colors, small_font)

    arm = TwoLinkArm(preferred_elbow="up")
    arm.set_home()
    show_grid = SHOW_GRID_DEFAULT

    # Alvo cartesiano (para desenhar e mover)
    target_xy: Optional[Tuple[float, float]] = None

    # Rastro das últimas posições executadas
    trail: Deque[Tuple[float, float]] = deque(maxlen=TRAIL_MAX_POINTS)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_TAB:
                    arm.preferred_elbow = "down" if arm.preferred_elbow == "up" else "up"
                elif event.key == pygame.K_g:
                    show_grid = not show_grid
                elif event.key == pygame.K_h:
                    arm.set_home()
                elif event.key == pygame.K_r:
                    target_xy = None
                    arm.target_alpha_deg = None
                    arm.target_beta_deg = None

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                # Só aceitar cliques dentro do grid
                if grid_rect.collidepoint(mx, my):
                    x_cm, y_cm = coord.screen_to_world(mx, my)
                    x_clamp, y_clamp = clamp_radius_to_workspace(LINK1_CM, LINK2_CM, x_cm, y_cm)
                    target_xy = (x_clamp, y_clamp)
                    arm.set_target_xy(x_clamp, y_clamp)

        # Leitura contínua do teclado para mover alvo
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT]:
            dx -= 1
        if keys[pygame.K_RIGHT]:
            dx += 1
        if keys[pygame.K_UP]:
            dy += 1  # y para cima no mundo
        if keys[pygame.K_DOWN]:
            dy -= 1

        if dx != 0 or dy != 0:
            # Seleciona velocidade
            speed = TARGET_MOVE_SPEED_CM_S
            if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                speed = TARGET_MOVE_SPEED_FAST_CM_S
            if keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]:
                speed = TARGET_MOVE_SPEED_SLOW_CM_S

            # Normaliza diagonal para manter módulo
            mag = math.hypot(dx, dy)
            ux = dx / mag
            uy = dy / mag

            # Inicializa alvo no EE atual, se não houver
            if target_xy is None:
                (_, _), (ex, ey) = arm.current_fk()
                target_xy = (ex, ey)

            tx, ty = target_xy
            tx += ux * speed * dt
            ty += uy * speed * dt

            # Clamp ao workspace geométrico
            tx, ty = clamp_radius_to_workspace(LINK1_CM, LINK2_CM, tx, ty)
            # Clamp adicional ao range do grid (opcionalmente mantém visível)
            tx = max(-GRID_RANGE_CM, min(GRID_RANGE_CM, tx))
            ty = max(-GRID_RANGE_CM, min(GRID_RANGE_CM, ty))

            target_xy = (tx, ty)
            arm.set_target_xy(tx, ty)

        # Atualização do braço
        just_reached = arm.update(dt)
        if just_reached:
            # adiciona posição executada ao rastro
            (_, _), (x2, y2) = arm.current_fk()
            if len(trail) == 0 or (abs(trail[-1][0] - x2) > 1e-6 or abs(trail[-1][1] - y2) > 1e-6):
                trail.append((x2, y2))

        # Render: fundo
        screen.fill(colors.GRID_BG)

        # HUD/painel à esquerda
        (_, _), (x2, y2) = arm.current_fk()
        alpha_deg, beta_deg, ws_ok, lim_ok = arm.get_status()
        reach_min = abs(LINK1_CM - LINK2_CM)
        reach_max = LINK1_CM + LINK2_CM

        hud.draw(
            screen,
            panel_rect=panel_rect,
            alpha_deg=alpha_deg,
            beta_deg=beta_deg,
            ee_pos_cm=(x2, y2),
            target_xy=target_xy,
            elbow_pref=arm.preferred_elbow,
            workspace_ok=ws_ok,
            limits_ok=lim_ok,
            is_moving=arm.is_moving(),
            l1_cm=LINK1_CM,
            l2_cm=LINK2_CM,
            reach_min_cm=reach_min,
            reach_max_cm=reach_max,
            px_per_cm=px_per_cm,
            grid_range_cm=GRID_RANGE_CM,
            speeds_cm_s=(TARGET_MOVE_SPEED_CM_S, TARGET_MOVE_SPEED_FAST_CM_S, TARGET_MOVE_SPEED_SLOW_CM_S)
        )

        # Linha separadora entre painel e grid
        pygame.draw.line(screen, colors.PANEL_BORDER, (panel_rect.right, 0), (panel_rect.right, WINDOW_HEIGHT), 3)

        # Grid e elementos do grid
        if show_grid:
            grid.draw(screen, coord, grid_rect)

        # Desenhar rastro (linhas e pontos)
        if len(trail) >= 1:
            # Linhas entre os pontos do rastro
            for i in range(1, len(trail)):
                p1s = coord.world_to_screen(*trail[i - 1])
                p2s = coord.world_to_screen(*trail[i])
                pygame.draw.line(screen, colors.TRAIL, p1s, p2s, 2)
            # Pontos do rastro
            for p in trail:
                ps = coord.world_to_screen(*p)
                pygame.draw.circle(screen, colors.TRAIL, ps, 4)

        # Desenhar alvo no grid (se existir)
        if target_xy is not None:
            ts = coord.world_to_screen(*target_xy)
            if grid_rect.collidepoint(*ts):
                pygame.draw.circle(screen, colors.TARGET, ts, 5, 1)
                pygame.draw.line(screen, colors.TARGET, (ts[0] - 8, ts[1]), (ts[0] + 8, ts[1]), 1)
                pygame.draw.line(screen, colors.TARGET, (ts[0], ts[1] - 8), (ts[0], ts[1] + 8), 1)

        # Desenhar braço por cima
        arm.draw(screen, coord, colors)

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()