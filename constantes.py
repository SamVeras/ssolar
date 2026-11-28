from classes import Color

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
