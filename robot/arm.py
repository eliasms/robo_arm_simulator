# robot/arm.py
from typing import Optional, Tuple

import pygame

from config import (
    LINK1_CM, LINK2_CM,
    ALPHA_LIMIT_DEG, BETA_LIMIT_DEG,
    MAX_JOINT_SPEED_DEG_S, EPS_DEG,
    ANGLE_QUANTIZATION_DEG,
    Colors
)
from robot.kinematics import (
    forward_kinematics_2r, inverse_kinematics_2r,
    rad2deg, deg2rad, normalize_deg
)

class TwoLinkArm:
    """
    Modelo cinemático de um braço 2R com limites de junta e animação por velocidade angular limitada.
    Agora a execução é quantizada em graus inteiros (ou passo configurado).
    """
    def __init__(self, preferred_elbow: str = "up"):
        self.l1 = LINK1_CM
        self.l2 = LINK2_CM
        self.alpha_deg = 0.0
        self.beta_deg = 0.0
        self.target_alpha_deg: Optional[float] = None
        self.target_beta_deg: Optional[float] = None
        self.preferred_elbow = preferred_elbow  # "up" ou "down"
        self.last_reachable_workspace = True
        self.last_respected_limits = True

    @property
    def lengths(self) -> Tuple[float, float]:
        return self.l1, self.l2

    @property
    def joint_limits(self) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        return ALPHA_LIMIT_DEG, BETA_LIMIT_DEG

    @staticmethod
    def _quantize_angle(angle_deg: float) -> float:
        """
        Quantiza o ângulo para um múltiplo de ANGLE_QUANTIZATION_DEG (tipicamente 1.0 => inteiros).
        """
        step = ANGLE_QUANTIZATION_DEG
        return round(angle_deg / step) * step

    def current_fk(self) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        a = deg2rad(self.alpha_deg)
        b = deg2rad(self.beta_deg)
        return forward_kinematics_2r(self.l1, self.l2, a, b)

    def is_moving(self) -> bool:
        if self.target_alpha_deg is None or self.target_beta_deg is None:
            return False
        da = abs(normalize_deg(self.target_alpha_deg - self.alpha_deg))
        db = abs(normalize_deg(self.target_beta_deg - self.beta_deg))
        return (da > EPS_DEG) or (db > EPS_DEG)

    def set_home(self) -> None:
        """
        Define postura 'esticada para a direita': alfa=0, beta=0 dentro dos limites,
        já quantizada para respeitar o servo.
        """
        a = self._quantize_angle(0.0)
        b = self._quantize_angle(0.0)
        self.alpha_deg = self._saturate(a, *ALPHA_LIMIT_DEG)
        self.beta_deg = self._saturate(b, *BETA_LIMIT_DEG)
        self.target_alpha_deg = None
        self.target_beta_deg = None

    def set_target_xy(self, x_cm: float, y_cm: float) -> None:
        """
        Define um alvo cartesiano. Resolve IK, aplica preferência (up/down), limitações e
        quantiza os alvos de juntas para múltiplos de ANGLE_QUANTIZATION_DEG.
        """
        sols = inverse_kinematics_2r(self.l1, self.l2, x_cm, y_cm)
        self.last_reachable_workspace = sols is not None

        if sols is None:
            self.target_alpha_deg = None
            self.target_beta_deg = None
            return

        (t1_up, t2_up), (t1_dn, t2_dn) = sols
        cand_up = (rad2deg(t1_up), rad2deg(t2_up))
        cand_dn = (rad2deg(t1_dn), rad2deg(t2_dn))

        # Normalizar para (-180, 180]
        cand_up = (normalize_deg(cand_up[0]), normalize_deg(cand_up[1]))
        cand_dn = (normalize_deg(cand_dn[0]), normalize_deg(cand_dn[1]))

        # Quantizar candidatos
        cand_up_q = (self._quantize_angle(cand_up[0]), self._quantize_angle(cand_up[1]))
        cand_dn_q = (self._quantize_angle(cand_dn[0]), self._quantize_angle(cand_dn[1]))

        def within_limits(a_deg: float, b_deg: float) -> bool:
            a_min, a_max = ALPHA_LIMIT_DEG
            b_min, b_max = BETA_LIMIT_DEG
            return (a_min <= a_deg <= a_max) and (b_min <= b_deg <= b_max)

        # Escolha por preferência e proximidade do estado atual (em espaço de juntas já quantizado)
        choices = []
        if within_limits(*cand_up_q):
            choices.append(("up", cand_up_q, self._distance_in_joint_space(cand_up_q)))
        if within_limits(*cand_dn_q):
            choices.append(("down", cand_dn_q, self._distance_in_joint_space(cand_dn_q)))

        if choices:
            preferred = [c for c in choices if c[0] == self.preferred_elbow]
            if preferred:
                _, (a, b), _ = min(preferred, key=lambda x: x[2])
            else:
                _, (a, b), _ = min(choices, key=lambda x: x[2])
            self.last_respected_limits = True
            self.target_alpha_deg = a
            self.target_beta_deg = b
            return

        # Se nenhuma solução respeita limites, saturar ao mais próximo (melhor esforço), já quantizado
        self.last_respected_limits = False
        candidates = [("up", cand_up_q, self._distance_in_joint_space(cand_up_q)),
                      ("down", cand_dn_q, self._distance_in_joint_space(cand_dn_q))]
        _, (a_raw, b_raw), _ = min(candidates, key=lambda x: x[2])
        a_sat = self._saturate(a_raw, *ALPHA_LIMIT_DEG)
        b_sat = self._saturate(b_raw, *BETA_LIMIT_DEG)
        self.target_alpha_deg = a_sat
        self.target_beta_deg = b_sat

    def _distance_in_joint_space(self, target: Tuple[float, float]) -> float:
        da = abs(normalize_deg(target[0] - self.alpha_deg))
        db = abs(normalize_deg(target[1] - self.beta_deg))
        return da + db

    @staticmethod
    def _saturate(val: float, vmin: float, vmax: float) -> float:
        return max(vmin, min(vmax, val))

    def update(self, dt: float) -> bool:
        """
        Avança os ângulos atuais em direção ao alvo, respeitando velocidade angular máxima.
        Aplica quantização por frame. Retorna True se acabou de alcançar o alvo neste frame.
        """
        was_moving = self.is_moving()

        if self.target_alpha_deg is None or self.target_beta_deg is None:
            return False

        max_step = MAX_JOINT_SPEED_DEG_S * dt

        def step_towards(cur: float, tgt: float) -> float:
            diff = normalize_deg(tgt - cur)
            if abs(diff) <= max_step:
                new_val = tgt
            else:
                new_val = cur + max_step * (1.0 if diff > 0.0 else -1.0)
            # Quantização da execução
            new_val = self._quantize_angle(new_val)
            return new_val

        self.alpha_deg = step_towards(self.alpha_deg, self.target_alpha_deg)
        self.beta_deg = step_towards(self.beta_deg, self.target_beta_deg)

        # Se estiver suficientemente perto (compatível com passo), trave exatamente no alvo
        if (abs(normalize_deg(self.alpha_deg - self.target_alpha_deg)) <= EPS_DEG and
                abs(normalize_deg(self.beta_deg - self.target_beta_deg)) <= EPS_DEG):
            self.alpha_deg = self.target_alpha_deg
            self.beta_deg = self.target_beta_deg

        now_moving = self.is_moving()
        just_reached = was_moving and (not now_moving)
        return just_reached

    def draw(self, surface, coord_transform, colors: Colors = Colors()) -> None:
        """
        Desenha elos e juntas.
        """
        (x1, y1), (x2, y2) = self.current_fk()
        base = coord_transform.world_to_screen(0.0, 0.0)
        j1 = coord_transform.world_to_screen(x1, y1)
        ee = coord_transform.world_to_screen(x2, y2)

        # Elo 1 e 2
        pygame.draw.line(surface, colors.ARM, base, j1, 6)
        pygame.draw.line(surface, colors.ARM, j1, ee, 6)

        # Juntas e efetuador
        pygame.draw.circle(surface, colors.JOINT, base, 8)
        pygame.draw.circle(surface, colors.JOINT, j1, 8)
        pygame.draw.circle(surface, colors.TARGET, ee, 6)

    def get_status(self) -> Tuple[float, float, bool, bool]:
        """
        Retorna (alfa_deg, beta_deg, workspace_ok, limits_ok).
        """
        return self.alpha_deg, self.beta_deg, self.last_reachable_workspace, self.last_respected_limits