import math

# Unidades: UA, massa solar, ano. G = 4π² (convenção simplificada)
GRAVITACAO: float = 4 * math.pi**2  # [6.67430e-11 m^3 kg^-1 s^-2]
UA: float = 149_597_870_700.0  # metros
MASSA_SOLAR: float = 1.98847e30  # kg
SUAVIZACAO: float = 1e-5  # Fator de suavização para evitar singularidades na força gravitacional
TRAJETORIA_MAX: int = 100  # Número máximo de pontos na trajetória de um corpo orbital

PASSOS_POR_ANO: int = 365  # Número de passos de integração por ano

DT: float = 1.0 / PASSOS_POR_ANO  # Passo de integração (em anos)

KMS_POR_UA_ANO: float = UA / (365.25 * 24 * 3600 * 1000)  # ~ 4.74047
