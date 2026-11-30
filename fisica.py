from math import pi, radians, sqrt

# Unidades: UA, massa solar, ano. G = 4π² (convenção simplificada)
GRAVITACAO: float = 4 * pi**2  # G em UA³ / (M_sol * ano²) [6.67430e-11 m^3 kg^-1 s^-2]
UA: float = 149_597_870_700.0  # metros
MASSA_SOLAR: float = 1.98847e30  # kg
SUAVIZACAO: float = 1e-5  # Fator de suavização para evitar singularidades na força gravitacional
TRAJETORIA_MAX: int = 100  # Número máximo de pontos na trajetória de um corpo orbital
TRAJETORIA_PERIODO_PADRAO: float = 1.0  # (anos) A trajetória guarda ~1 período; este é o usado se o corpo não informar

DIAS_POR_ANO: float = 365.25  # considerando anos bissextos # TODO utilizar uma escala menor ainda?
# 1461 = 6 horas [24h/6h = 4 passos/dia, 365.25 dias * 4 passos/dia = 1461 passos/ano]
PASSOS_POR_ANO: int = 1461  # Número de passos de integração por ano
PASSOS_MIN_ORBITA: int = 20  # Órbitas com menos menos passos que isso são imprecisas/instáveis e são descartadas
DT: float = 1.0 / PASSOS_POR_ANO  # Passo de integração (em anos)

KMS_POR_UA_ANO: float = UA / (DIAS_POR_ANO * 24 * 3600 * 1000)  # ~ 4.74047

# etc
ANGULO_OURO: float = 180 * (3 - sqrt(5))
ANGULO_OURO_RAD: float = radians(ANGULO_OURO)
