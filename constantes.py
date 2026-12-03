from classes import Color
from fisica import DIAS_POR_ANO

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
RAIO_MIN_PIXELS_LUA: float = 1.0  # Raio mínimo de um corpo em pixels (para não sumir na tela)
MAX_REGUAS: int = 5  # Número máximo de réguas desenhadas na tela, adicionar mais remove a mais antiga
DISTANCIA_NOME_LUAS: float = 30.0  # Distância da câmera para mostrar o nome das luas

TIMER: int = 8  # ms entre quadros (independente de DT)
ORCAMENTO_SIMULACAO: float = 0.010  # máx. de segundos reais gastos em passos de física por chamada do timer
PASSOS_POR_TICK: int = 2

VELOCIDADES: dict[bytes, tuple[str, float]] = {
    b"1": ("1 segundo/s", 1 / (DIAS_POR_ANO * 24 * 60 * 60)),
    b"2": ("1 minuto/s", 1 / (DIAS_POR_ANO * 24 * 60)),
    b"3": ("1 hora/s", 1 / (DIAS_POR_ANO * 24)),
    b"4": ("1 dia/s", 1 / DIAS_POR_ANO),
    b"5": ("1 semana/s", 7 / DIAS_POR_ANO),
    b"6": ("2 semanas/s", 14 / DIAS_POR_ANO),
    b"7": ("1 mês/s", 1 / 12),
    b"8": ("2 meses/s", 2 / 12),
    b"9": ("6 meses/s", 6 / 12),
    b"0": ("1 anos/s", 1.0),
}
VELOCIDADE_PADRAO: bytes = b"4"

# Janela
WIN_TITLE: bytes = "Simulação do Sistema Solar".encode()
WIN_WIDTH: int = 1200
WIN_HEIGHT: int = 800

# Cores
WIN_BG_COLOR: Color = Color(0.05, 0.05, 0.03)
WIN_FG_COLOR: Color = Color(1 - 0.05, 1 - 0.05, 1 - 0.03)
EIXO_X_COR: Color = Color(1.0, 0.0, 0.0)
EIXO_Y_COR: Color = Color(0.0, 1.0, 0.0)
EIXO_Z_COR: Color = Color(0.0, 0.0, 1.0)
REGUA_COR: Color = Color(1.0, 0.75, 0.0)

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
ZOOM_MIN: float = 0.01
FOV_PADRAO: float = 60.0
FOV_PASSO: float = 1.0
FOV_MAX: float = 120.0
FOV_MIN: float = 1.0
VETORES_ESCALA: float = 0.001  # Escala para visualização dos vetores dos corpos
