# Simulador de Braço Robótico 2DOF (Pygame)

Simulador interativo de um manipulador planar 2DOF, baseado em Pygame.

Inclui cinemática direta e inversa com preferência de cotovelo, limites de junta, controle por mouse/teclado, grade métrica [-30, 30] cm com rótulos a cada 5 cm e rastro das últimas 10 posições.

![2DOF Simulator](2DOF_Simulator.gif)

### Principais recursos
- Braço 2R com elos de 14.3 cm e 12.76 cm, limites de junta ±135° e preferência de cotovelo (up/down).
- Cinemática inversa fechada com seleção entre soluções por proximidade e preferência.
- Grade centrada no efetuador com escala automática para exibir [-30, 30] cm em X e Y.
- Linhas de 1 cm e realces a cada 5 cm, com rótulos numéricos nos eixos a cada 5 cm.
- Controle do alvo por clique no grid e por setas (contínuo), com Shift (rápido) e Ctrl (preciso).
- Rastro das últimas 10 posições realmente alcançadas pelo efetuador.
- Execução quantizada de ângulos (1°): juntas e alvos são quantizados para inteiros, refletindo o servo real.
- HUD lateral com status completo: ângulos, posição, alvo, IK, alertas e especificações.

### Requisitos
- Python 3.9+ (recomendado 3.10+)
- Pygame 2.x

### Instalação
- Crie e ative um ambiente virtual (opcional).
- Instale dependências:
  - pip install pygame

### Execução
- python main.py
- Janela abre com painel à esquerda e grid à direita.
- O grid mostra eixos e escala, com origem no centro e Y crescente para cima no mundo.

### Controles
- Clique esquerdo no grid: define o alvo cartesiano (é clampado ao workspace do braço).
- Setas: move o alvo continuamente em cm/s.
  - Shift: velocidade rápida.
  - Ctrl: velocidade precisa.
- TAB: alterna solução IK (cotovelo up/down).
- G: alterna visibilidade da grade.
- H: postura home (alfa=0°, beta=0°).
- R: limpar alvo atual.
- ESC: sair.

### Arquitetura do projeto
- config.py
  - Cores, dimensões, constantes físicas, velocidades, range do grid, rótulos, fonte.
  - Quantização angular ANGLE_QUANTIZATION_DEG (1.0 por padrão).
- utils/coords.py
  - CoordTransformer: conversões mundo(cm) ↔ tela(px), origem no centro do grid.
- robot/kinematics.py
  - Cinemática direta/inversa 2R, utilitários (deg↔rad, normalização).
  - clamp_radius_to_workspace: clamp radial ao anel [|l1−l2|, l1+l2].
- robot/arm.py
  - Estado do braço, limites, target de juntas por IK, atualização com velocidade limitada.
  - Quantização aplicada nos alvos e a cada frame.
- ui/grid.py
  - Render do grid, eixos, linhas 1 cm, major de 5 cm, rótulos a cada 5 cm.
- ui/hud.py
  - Painel com seções: Ângulos, Posição, Alvo, Status, Controles, Especificações.
- main.py
  - Loop principal, eventos, coord transform do grid, desenho do rastro, orquestração.

### Configuração (principais opções em config.py)
- LINK1_CM = 14.3, LINK2_CM = 12.76
- ALPHA_LIMIT_DEG = (-135, 135), BETA_LIMIT_DEG = (-135, 135)
- GRID_RANGE_CM = 30 (exibe [-30, 30] cm)
- TICK_LABEL_EVERY_CM = 5 (rótulos a cada 5 cm)
- GRID_MAJOR_EVERY_CM = 5 (linhas mais fortes a cada 5 cm)
- TARGET_MOVE_SPEED_CM_S = 12.0, FAST = 28.0, SLOW = 4.0
- MAX_JOINT_SPEED_DEG_S = 180.0, EPS_DEG = 0.5
- ANGLE_QUANTIZATION_DEG = 1.0 (juntas em graus inteiros)
- TRAIL_MAX_POINTS = 10
- SIDEBAR_WIDTH, FONT_NAME, FONT_SIZE, SMALL_FONT_SIZE, WINDOW_WIDTH/HEIGHT

### Modelo e cinemática
- Cinemática direta: (x1, y1) no fim do elo 1 e (x2, y2) no efetuador por ângulos alfa e beta relativos.
- Cinemática inversa: duas soluções fechadas (cotovelo up e down); são avaliadas quanto aos limites e proximidade do estado atual.
- Limites de junta aplicados ao definir target; se ambas soluções violarem, faz-se melhor esforço por saturação.

### Quantização de ângulos (servos reais)
- Alvos de junta obtidos pela IK são quantizados em múltiplos de ANGLE_QUANTIZATION_DEG.
- A atualização por frame também quantiza o valor aplicado, garantindo execução discreta.
- A tolerância de chegada EPS_DEG = 0.5 evita ficar “oscilando” entre dois inteiros.

### Dicas de uso
- Use Shift/Ctrl para ajustes rápidos/fino do alvo com as setas.
- O rastro armazena apenas posições alcançadas (quando o braço para), facilitando avaliar trajetos.
- Se os rótulos de eixo ficarem densos, reduza a fonte em config.py ou aumente a janela.

### Roadmap (ideias futuras)
- Interpolação de trajetória em espaço cartesiano (S-curve) e limitação de aceleração.
- Seleção de solução IK automática baseada em heurística de continuidade.
- Integração com hardware (serial) e mapeamento de graus para PWM do servo.
- Ferramentas de calibração e visualização de limites por setor.
- Exportação/importação de waypoints e execução em loop.

### Solução de problemas
- Pygame não abre janela:
  - Verifique instalação do Pygame e drivers de vídeo.
  - Teste com um script mínimo (pygame.init(); display.set_mode(...)).
- O alvo não é alcançado:
  - Pode estar fora do anel de alcance; a interface alerta no painel.
  - O clamp ao grid não garante alcançabilidade sem a verificação do workspace.
- Ângulos fracionários aparecendo:
  - Confirme ANGLE_QUANTIZATION_DEG = 1.0 e EPS_DEG = 0.5 em config.py.