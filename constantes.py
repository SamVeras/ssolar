from classes import Color

# Visualização
ESPESSURA_LINHAS: float = 1.5  # Espessura das linhas desenhadas na tela
DISTANCIA_MOUSE_NOMES: int = 20  # Distância do mouse para mostrar o nome do corpo (em pixels)
DISTANCIA_CLICK: int = 10  # Distância do mouse para selecionar um corpo (em pixels)
LIMIAR_ARRASTO: int = 5  # Movimento mínimo (em pixels) com o botão pressionado para contar como arrasto
TRAJETORIA_ALPHA: float = 0.4  # Maior transparência da trajetória
TAMANHO_GRADE_EIXOS: float = 100.0
ESCALA_ESPACIAL: float = 100.0  # Fator para ajustar distancias e tamanhos para visualização
FPS_UPDATE_RATE: int = 6  # Quantas vezes por segundo o FPS é atualizado na tela
RAIO_MIN_PIXELS: float = 3.0  # Raio mínimo de um corpo em pixels (para não sumir na tela)

TIMER: int = 8  # ms entre quadros (independente de DT)
ORCAMENTO_SIMULACAO: float = 0.010  # máx. de segundos reais gastos em passos de física por chamada do timer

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
DISTANCIA_CLIP: float = 100000.0
CLIP_PERTO_FRACAO: float = 0.01  # palnno de corte próximo, como fração da distância da câmera ao alvo
AZIMUTE_PADRAO: float = 45.0
ELEVACAO_PADRAO: float = 35.264
ZOOM_PADRAO: float = 300.0
ZOOM_FATOR: float = 0.9  # scroll multiplica (zoom in) ou divide (zoom out)
ZOOM_MAX: float = 20000.0
ZOOM_MIN: float = 1.0
FOV_PADRAO: float = 60.0
FOV_PASSO: float = 1.0
FOV_MAX: float = 120.0
FOV_MIN: float = 1.0
VETORES_ESCALA: float = 0.5  # Escala para visualização dos vetores dos corpos
