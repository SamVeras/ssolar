import math

# Unidades: UA, massa solar, ano. G = 4π² (convenção simplificada)
GRAVITACAO: float = 4 * math.pi**2  # [6.67430e-11 m^3 kg^-1 s^-2]
UA: float = 149_597_870_700.0  # metros
MASSA_SOLAR: float = 1.98847e30  # kg
SUAVIZACAO: float = 1e-5  # Fator de suavização para evitar singularidades na força gravitacional
ESCALA_ESPACIAL: float = 100.0  # Fator para ajustar distancias e tamanhos para visualização
TRAJETORIA_MAX: int = 100  # Número máximo de pontos na trajetória de um corpo orbital

PASSOS_POR_ANO: int = 365  # Número de passos de integração por ano

UPDATE_RATE: float = 120.0  # Taxa de atualização do sistema por segundo
DT: float = 1.0 / PASSOS_POR_ANO  # Passo de integração (em anos)
FPS_UPDATE_RATE: int = 6  # Quantas vezes por segundo o FPS é atualizado na tela

KMS_POR_UA_ANO: float = UA / (365.25 * 24 * 3600 * 1000)  # ~ 4.74047

MASSA_TERRA: float = 3.0035e-6
MASSA_LUA: float = 3.694e-8
MASSA_SOL: float = 1.0

DENSIDADE_TERRA: float = 5514.0
DENSIDADE_LUA: float = 3344.0
DENSIDADE_SOL: float = 1408.0

DISTANCIA_SOL_TERRA: float = 1.0
DISTANCIA_TERRA_LUA: float = 0.00256955529
