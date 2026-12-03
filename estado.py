import time

import constantes as c
from classes import (
    AxisMode,
    Color,
    GridMode,
    GuideMode,
    NameMode,
    Point3D,
    PointInt,
    ProjectionMode,
    Regua,
    SizeMode,
    VectorMode,
    ViewMode,
)
from constantes import AZIMUTE_PADRAO, ELEVACAO_PADRAO, FOV_PADRAO, WIN_BG_COLOR, WIN_FG_COLOR, ZOOM_PADRAO
from nbody import Orbital, SistemaOrbital

# ======================================================== #
#                     VARIÁVEIS GLOBAIS                    #
# ======================================================== #

sistema = SistemaOrbital()  # Instância do sistema n-body

pausado: bool = False
velocidade_tecla: bytes = c.VELOCIDADE_PADRAO
limitado_cpu: bool = False  # verdadeiro quando a cpu não dá conta de simular na velocidade pedida
tempo_acumulado: float = 0.0
ultimo_tempo: float = -1.0

fps: float = 0.0
frame_count: int = 0
ultimo_fps: float = time.perf_counter()

projecao_atual = ProjectionMode(1)
viewmode_atual = ViewMode(1)
namemode_atual = NameMode(1)
gridmode_atual = GridMode(2)
sizemode_atual = SizeMode(1)
axismode_atual = AxisMode(1)
guidemode_atual = GuideMode(1)
vectormode_atual = VectorMode(1)

camera_azimute: float = AZIMUTE_PADRAO
camera_elevacao: float = ELEVACAO_PADRAO
camera_distancia: float = ZOOM_PADRAO
camera_fov: float = FOV_PADRAO
corpo_foco: Orbital | None = None  # corpo que a câmera está olhando (None = olhar para o centro do sistema)
mouse_pressionado: bool = False
mouse_anterior: PointInt = PointInt(0, 0)  # Posição do evento anterior (delta da câmera e modo NEAR dos nomes)
mouse_inicio: PointInt = PointInt(0, 0)  # Onde o botão foi pressionado (decide clique x arrasto)
mouse_arrastado: bool = False

mostrar_interface: bool = True
mostrar_trajetoria: bool = True
mostrar_caixa: bool = True

# dark_mode: bool = True
cor_fg: Color = WIN_FG_COLOR
cor_bg: Color = WIN_BG_COLOR

corpo_selecionado: Orbital | None = None
reguas: list[Regua] = []
regua_ponto: Point3D | None = None  # variável para armazenar o ponto inicial da régua

dt_maximo: float = float("inf")  # Inicializado pelo sistema orbital na criação
ultimo_dt: float = 0.0
