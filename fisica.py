import math

# Unidades: UA, massa solar, ano. G = 4π² (convenção simplificada)
GRAVITACAO: float = 4 * math.pi**2  # G em UA³ / (M_sol * ano²) [6.67430e-11 m^3 kg^-1 s^-2]
UA: float = 149_597_870_700.0  # metros
MASSA_SOLAR: float = 1.98847e30  # kg
SUAVIZACAO: float = 1e-5  # Fator de suavização para evitar singularidades na força gravitacional
TRAJETORIA_MAX: int = 100  # Número máximo de pontos na trajetória de um corpo orbital
TRAJETORIA_PERIODO_PADRAO: float = 1.0  # (anos) A trajetória guarda ~1 período; este é o usado se o corpo não informar

DIAS_POR_ANO: float = 365.25  # considerando anos bissextos # TODO utilizar uma escala menor ainda?
# 1461 = 6 horas [24h/6h = 4 passos/dia, 365.25 dias * 4 passos/dia = 1461 passos/ano]
# 8766 = 1 hora [24h/1h = 24 passos/dia, 365.25 dias * 24 passos/dia = 8766 passos/ano]
PASSOS_POR_ANO_LISTA: dict[str, int] = {
    "6h": 1461,  # 6 horas [24h/6h = 4 passos/dia,   365.25 dias * 4 passos/dia   = 1461 passos/ano]
    "5h": 1753,  # 5 horas [24h/5h = 4.8 passos/dia, 365.25 dias * 4.8 passos/dia = 1753 passos/ano]
    "4h": 2192,  # 4 horas [24h/4h = 6 passos/dia,   365.25 dias * 6 passos/dia   = 2192 passos/ano]
    "3h": 2922,  # 3 horas [24h/3h = 8 passos/dia,   365.25 dias * 8 passos/dia   = 2922 passos/ano]
    "2h": 4383,  # 2 horas [24h/2h = 12 passos/dia,  365.25 dias * 12 passos/dia  = 4383 passos/ano]
    "1h": 8766,  # 1 hora  [24h/1h = 24 passos/dia,  365.25 dias * 24 passos/dia  = 8766 passos/ano]
}
PASSOS_POR_ANO: int = PASSOS_POR_ANO_LISTA["2h"]  # Número de passos de integração por ano
PASSOS_MIN_ORBITA: int = 20  # Órbitas com menos menos passos que isso são imprecisas/instáveis e são descartadas
DT: float = 1.0 / PASSOS_POR_ANO  # Passo de integração (em anos)

KMS_POR_UA_ANO: float = UA / (DIAS_POR_ANO * 24 * 3600 * 1000)  # ~ 4.74047

# etc
ANGULO_OURO: float = 180 * (3 - math.sqrt(5))
ANGULO_OURO_RAD: float = math.radians(ANGULO_OURO)
