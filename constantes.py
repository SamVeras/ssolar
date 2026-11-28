import math

import OpenGL.GLUT as glut

from classes import Color

FONTE = glut.GLUT_BITMAP_HELVETICA_12  # pyright: ignore
ESPESSURA_LINHAS: float = 1.5  # Espessura das linhas desenhadas na tela
DISTANCIA_MOUSE_NOMES: int = 20  # Distância do mouse para mostrar o nome do corpo (em pixels)
DISTANCIA_CLICK: int = 10  # Distância do mouse para selecionar um corpo (em pixels)
TRAJETORIA_MAX: int = 100  # Número máximo de pontos na trajetória de um corpo orbital
TRAJETORIA_ALPHA: float = 0.4  # Maior transparência da trajetória
TAMANHO_GRADE_EIXOS: float = 100.0

# Janela
WIN_TITLE: bytes = b"Interpolacao de Polinomios"
WIN_WIDTH: int = 1200
WIN_HEIGHT: int = 800

# Cores
WIN_BG_COLOR: Color = Color(0.05, 0.05, 0.03)
WIN_FG_COLOR: Color = Color(1 - 0.05, 1 - 0.05, 1 - 0.03)
EIXO_X_COR: Color = Color(1.0, 0.0, 0.0)
EIXO_Y_COR: Color = Color(0.0, 1.0, 0.0)
EIXO_Z_COR: Color = Color(0.0, 0.0, 1.0)

VEL_COR: Color = Color(0.0, 1.0, 1.0)  # Cor do vetor de velocidade
ATRACAO_COR: Color = Color(1.0, 1.0, 0.0)  # Cor do vetor de atração

# Simulação
UPDATE_RATE: float = 120.0  # Taxa de atualização do sistema por segundo
DT: float = 1.0 / UPDATE_RATE  # Passo de integração do sistema (em segundos)
TIMER: int = int(DT * 1000)  # Intervalo de tempo para o timer (em milissegundos)
FPS_UPDATE_RATE: int = 6  # Quantas vezes por segundo o FPS é atualizado na tela

# Física
# ESCALA: float = 500_000_000  # 1px = 500.000.000 metros (500 milhões de metros)
# DENSIDADE_PADRAO: float = 1.0  # Densidade padrão para corpos orbitais
# GRAVITACAO: float = 6.67430e-11  # Constante gravitacional universal [6.67430e-11]

# Com unidade astronômica (UA) e ano como unidade de tempo, a constante gravitacional é:
GRAVITACAO: float = 4 * math.pi**2
UA: float = 149_597_870_700.0
MASSA_SOLAR: float = 1.98847e30
SUAVIZACAO: float = 0.001  # Fator de suavização para evitar singularidades na força gravitacional
ESCALA_ESPACIAL: float = 100.0  # Fator para ajustar distancias e tamanhos para visualização


# Camera
MOUSE_SENSIBILIDADE: float = 0.3
DISTANCIA_CLIP: float = 10000.0
AZIMUTE_PADRAO: float = 45.0
ELEVACAO_PADRAO: float = 35.264
ZOOM_PADRAO: float = 100.0
ZOOM_PASSO: float = 10.0  # TODO zoom exponencial
ZOOM_MAX: float = 5000.0
ZOOM_MIN: float = 1.0
FOV_PADRAO: float = 60.0
FOV_PASSO: float = 1.0
FOV_MAX: float = 120.0
FOV_MIN: float = 1.0
VETORES_ESCALA: float = 0.5  # Escala para visualização dos vetores dos corpos

# Demonstração (usando unidades astronômicas)

MASSA_TERRA: float = 3.0035e-6
DENSIDADE_TERRA: float = 5514.0

MASSA_LUA: float = 3.694e-8
DENSIDADE_LUA: float = 3344.0

MASSA_SOL: float = 1.0
DENSIDADE_SOL: float = 1408.0

DISTANCIA_SOL_TERRA: float = UA
DISTANCIA_TERRA_LUA: float = 0.00256955529
