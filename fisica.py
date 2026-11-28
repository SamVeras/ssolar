import math

GRAVITACAO: float = 4 * math.pi**2  # [6.67430e-11 m^3 kg^-1 s^-2]
UA: float = 149_597_870_700.0  # metros
MASSA_SOLAR: float = 1.98847e30  # kg
SUAVIZACAO: float = 0.001  # Fator de suavização para evitar singularidades na força gravitacional
ESCALA_ESPACIAL: float = 100.0  # Fator para ajustar distancias e tamanhos para visualização

UPDATE_RATE: float = 120.0  # Taxa de atualização do sistema por segundo
DT: float = 1.0 / UPDATE_RATE  # Passo de integração do sistema (em segundos)
TIMER: int = int(DT * 1000)  # Intervalo de tempo para o timer (em milissegundos)
FPS_UPDATE_RATE: int = 6  # Quantas vezes por segundo o FPS é atualizado na tela

MASSA_TERRA: float = 3.0035e-6
MASSA_LUA: float = 3.694e-8
MASSA_SOL: float = 1.0

DENSIDADE_TERRA: float = 5514.0
DENSIDADE_LUA: float = 3344.0
DENSIDADE_SOL: float = 1408.0

DISTANCIA_SOL_TERRA: float = UA
DISTANCIA_TERRA_LUA: float = 0.00256955529
