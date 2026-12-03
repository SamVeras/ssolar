# Unidades: UA, massa solar, ano. G = 4π² (convenção simplificada)
# G em UA³ / (M_sol * ano²) [k² * 365,25² = 39,476926 UA³/ano² = 6.67430e-11 m^3 kg^-1 s^-2]
GRAVITACAO: float = 0.01720209895**2 * 365.25**2  # aprox. 4 * math.pi**2
UA: float = 149_597_870_700.0  # metros
MASSA_SOLAR: float = 1.98847e30  # kg
SUAVIZACAO: float = 1e-5  # Fator de suavização para evitar singularidades na força gravitacional
TRAJETORIA_MAX: int = 200  # Número máximo de pontos na trajetória de um corpo orbital
TRAJETORIA_MIN_DIST: float = 5e-4  # Distância mínima entre pontos consecutivos da trajetória (UA)

DIAS_POR_ANO: float = 365.25  # considerando anos bissextos
# 1461 = 6 horas [24h/6h = 4 passos/dia, 365.25 dias * 4 passos/dia = 1461 passos/ano]
# 8766 = 1 hora [24h/1h = 24 passos/dia, 365.25 dias * 24 passos/dia = 8766 passos/ano]
PASSOS_POR_ANO_LISTA: dict[str, int] = {
    "24h": 365,  # 24 horas [24h/24h = 1 passo/dia, 365.25 dias * 1 passo/dia = 365 passos/ano]
    "12h": 730,  # 12 horas [24h/12h = 2 passos/dia, 365.25 dias * 2 passos/dia = 730 passos/ano]
    "6h": 1461,  # 6 horas [24h/6h = 4 passos/dia,   365.25 dias * 4 passos/dia   = 1461 passos/ano]
    "5h": 1753,  # 5 horas [24h/5h = 4.8 passos/dia, 365.25 dias * 4.8 passos/dia = 1753 passos/ano]
    "4h": 2192,  # 4 horas [24h/4h = 6 passos/dia,   365.25 dias * 6 passos/dia   = 2192 passos/ano]
    "3h": 2922,  # 3 horas [24h/3h = 8 passos/dia,   365.25 dias * 8 passos/dia   = 2922 passos/ano]
    "2h": 4383,  # 2 horas [24h/2h = 12 passos/dia,  365.25 dias * 12 passos/dia  = 4383 passos/ano]
    "1h": 8766,  # 1 hora  [24h/1h = 24 passos/dia,  365.25 dias * 24 passos/dia  = 8766 passos/ano]
    "30min": 17_532,  # 30 minutos [24h/0.5h = 48 passos/dia, 365.25 dias * 48 passos/dia = 17_532 passos/ano]
    "1min": 525_960,  # 1 minuto [24h/0.01667h = 1440 passos/dia, 365.25 dias * 1440 passos/dia = 525_960 passos/ano]
    "1seg": 31_557_600,  # 1 segundo [24h/0.0002778h = 86400 passos/dia, 365.25 dias * 86400 passos/dia = 31_557_600 passos/ano]
}
PASSOS_POR_ANO: int = PASSOS_POR_ANO_LISTA["6h"]  # Número de passos de integração por ano
PASSOS_MIN_ORBITA: int = 100  # Órbitas com menos menos passos que isso são imprecisas/instáveis e são descartadas
DT: float = 1.0 / PASSOS_POR_ANO  # Passo de integração (em anos)

# Ajusta uma variável de DT máximo para estabilizar órbitas com períodos pequenos. Por consequência, o passo de integração é menor, mas podemos incluir todas os corpos listados com órbitas estabilizadas.
# Se desativado, o passo de integração é maior, e os corpos com órbitas de períodos pequenos demais são removidos.
AJUSTAR_DT_INSTAVEIS: bool = True


KMS_POR_UA_ANO: float = UA / (DIAS_POR_ANO * 24 * 3600 * 1000)  # ~ 4.74047
